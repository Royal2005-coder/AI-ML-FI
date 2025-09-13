import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Any, Optional
import pickle
import torch
import torch.nn as nn
from sklearn.inspection import permutation_importance
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import shap
import lime
import lime.tabular
from captum.attr import (
    IntegratedGradients, 
    GradientShap, 
    DeepLift, 
    Saliency,
    LayerConductance,
    NeuronConductance
)
import warnings
warnings.filterwarnings('ignore')

class SHAPExplainer:
    """
    SHAP (SHapley Additive exPlanations) based model explanations
    """
    
    def __init__(self, model, X_train: np.ndarray, feature_names: List[str]):
        self.model = model
        self.X_train = X_train
        self.feature_names = feature_names
        self.explainer = None
        self.shap_values = None
        
    def initialize_explainer(self, explainer_type: str = 'tree'):
        """Initialize SHAP explainer based on model type"""
        
        if explainer_type == 'tree':
            # For tree-based models (RandomForest, XGBoost, etc.)
            self.explainer = shap.TreeExplainer(self.model)
        elif explainer_type == 'kernel':
            # Model-agnostic explainer (slower but works with any model)
            self.explainer = shap.KernelExplainer(
                self.model.predict_proba if hasattr(self.model, 'predict_proba') else self.model.predict,
                shap.sample(self.X_train, 100)  # Use sample for efficiency
            )
        elif explainer_type == 'linear':
            # For linear models
            self.explainer = shap.LinearExplainer(self.model, self.X_train)
        elif explainer_type == 'deep':
            # For deep learning models
            self.explainer = shap.DeepExplainer(self.model, self.X_train)
        else:
            raise ValueError(f"Unknown explainer type: {explainer_type}")
    
    def explain_predictions(self, X_test: np.ndarray) -> np.ndarray:
        """Generate SHAP values for test predictions"""
        if self.explainer is None:
            raise ValueError("Explainer not initialized. Call initialize_explainer() first.")
        
        self.shap_values = self.explainer.shap_values(X_test)
        return self.shap_values
    
    def plot_summary(self, max_display: int = 20):
        """Create SHAP summary plot"""
        if self.shap_values is None:
            raise ValueError("No SHAP values available. Call explain_predictions() first.")
        
        plt.figure(figsize=(12, 8))
        shap.summary_plot(
            self.shap_values, 
            self.X_train, 
            feature_names=self.feature_names,
            max_display=max_display,
            show=False
        )
        plt.title("SHAP Feature Importance Summary")
        plt.tight_layout()
        return plt.gcf()
    
    def plot_waterfall(self, instance_idx: int = 0):
        """Create SHAP waterfall plot for a single prediction"""
        if self.shap_values is None:
            raise ValueError("No SHAP values available.")
        
        shap.waterfall_plot(
            shap.Explanation(
                values=self.shap_values[instance_idx],
                base_values=self.explainer.expected_value,
                feature_names=self.feature_names
            )
        )
        return plt.gcf()
    
    def get_feature_importance(self) -> pd.DataFrame:
        """Get feature importance based on mean absolute SHAP values"""
        if self.shap_values is None:
            raise ValueError("No SHAP values available.")
        
        importance_scores = np.mean(np.abs(self.shap_values), axis=0)
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importance_scores
        }).sort_values('importance', ascending=False)
        
        return importance_df

class LIMEExplainer:
    """
    LIME (Local Interpretable Model-agnostic Explanations) for local explanations
    """
    
    def __init__(self, X_train: np.ndarray, feature_names: List[str], class_names: List[str]):
        self.X_train = X_train
        self.feature_names = feature_names
        self.class_names = class_names
        
        # Initialize LIME tabular explainer
        self.explainer = lime.tabular.LimeTabularExplainer(
            X_train,
            feature_names=feature_names,
            class_names=class_names,
            mode='classification',
            discretize_continuous=True
        )
    
    def explain_instance(self, instance: np.ndarray, predict_fn, num_features: int = 10):
        """Explain a single instance"""
        explanation = self.explainer.explain_instance(
            instance,
            predict_fn,
            num_features=num_features
        )
        return explanation
    
    def get_local_importance(self, instance: np.ndarray, predict_fn, num_features: int = 10) -> pd.DataFrame:
        """Get local feature importance for an instance"""
        explanation = self.explain_instance(instance, predict_fn, num_features)
        
        # Extract feature importance
        importance_data = []
        for feature, importance in explanation.as_list():
            importance_data.append({
                'feature': feature,
                'importance': importance
            })
        
        return pd.DataFrame(importance_data)

class DeepLearningExplainer:
    """
    Explainer for deep learning models using Captum
    """
    
    def __init__(self, model: nn.Module, feature_names: List[str]):
        self.model = model
        self.feature_names = feature_names
        self.model.eval()
        
        # Initialize different attribution methods
        self.integrated_gradients = IntegratedGradients(model)
        self.gradient_shap = GradientShap(model)
        self.deep_lift = DeepLift(model)
        self.saliency = Saliency(model)
    
    def explain_with_integrated_gradients(
        self, 
        inputs: torch.Tensor, 
        target: int = None,
        baselines: torch.Tensor = None
    ) -> torch.Tensor:
        """Explain using Integrated Gradients"""
        if baselines is None:
            baselines = torch.zeros_like(inputs)
        
        attributions = self.integrated_gradients.attribute(
            inputs, 
            baselines=baselines, 
            target=target
        )
        return attributions
    
    def explain_with_gradient_shap(
        self, 
        inputs: torch.Tensor, 
        baselines: torch.Tensor,
        target: int = None
    ) -> torch.Tensor:
        """Explain using Gradient SHAP"""
        attributions = self.gradient_shap.attribute(
            inputs,
            baselines=baselines,
            target=target
        )
        return attributions
    
    def explain_with_deep_lift(
        self, 
        inputs: torch.Tensor, 
        baselines: torch.Tensor = None,
        target: int = None
    ) -> torch.Tensor:
        """Explain using DeepLIFT"""
        if baselines is None:
            baselines = torch.zeros_like(inputs)
        
        attributions = self.deep_lift.attribute(
            inputs,
            baselines=baselines,
            target=target
        )
        return attributions
    
    def create_attribution_summary(
        self, 
        inputs: torch.Tensor,
        baselines: torch.Tensor = None,
        target: int = None
    ) -> pd.DataFrame:
        """Create comprehensive attribution summary using multiple methods"""
        
        if baselines is None:
            baselines = torch.zeros_like(inputs)
        
        # Get attributions from different methods
        ig_attr = self.explain_with_integrated_gradients(inputs, target, baselines)
        gs_attr = self.explain_with_gradient_shap(inputs, baselines, target)
        dl_attr = self.explain_with_deep_lift(inputs, baselines, target)
        sal_attr = self.saliency.attribute(inputs, target=target)
        
        # Convert to numpy and average across batch dimension if needed
        if len(ig_attr.shape) > 1:
            ig_attr = ig_attr.mean(dim=0)
            gs_attr = gs_attr.mean(dim=0)
            dl_attr = dl_attr.mean(dim=0)
            sal_attr = sal_attr.mean(dim=0)
        
        # Create summary DataFrame
        summary_df = pd.DataFrame({
            'feature': self.feature_names,
            'integrated_gradients': ig_attr.detach().cpu().numpy(),
            'gradient_shap': gs_attr.detach().cpu().numpy(),
            'deep_lift': dl_attr.detach().cpu().numpy(),
            'saliency': sal_attr.detach().cpu().numpy()
        })
        
        # Add average attribution
        summary_df['average_attribution'] = summary_df[
            ['integrated_gradients', 'gradient_shap', 'deep_lift', 'saliency']
        ].mean(axis=1)
        
        return summary_df.sort_values('average_attribution', key=abs, ascending=False)

class RecommendationExplainer:
    """
    Comprehensive explainer for recommendation systems
    """
    
    def __init__(self, model_type: str = 'ensemble'):
        self.model_type = model_type
        self.explainers = {}
        self.feature_names = []
        self.explanation_cache = {}
        
    def add_explainer(self, name: str, explainer: Any):
        """Add an explainer to the system"""
        self.explainers[name] = explainer
    
    def explain_recommendation(
        self, 
        user_features: np.ndarray,
        product_features: np.ndarray,
        model_prediction: float,
        user_id: str,
        product_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive explanation for a recommendation"""
        
        # Combine user and product features
        combined_features = np.concatenate([user_features, product_features])
        
        explanations = {
            'user_id': user_id,
            'product_id': product_id,
            'prediction_score': model_prediction,
            'explanations': {}
        }
        
        # Generate explanations using available explainers
        for explainer_name, explainer in self.explainers.items():
            try:
                if explainer_name == 'shap' and hasattr(explainer, 'shap_values'):
                    # SHAP explanation
                    if explainer.shap_values is not None:
                        instance_shap = explainer.shap_values[0]  # Assuming single instance
                        top_features = self._get_top_features(instance_shap, self.feature_names, top_k=5)
                        explanations['explanations']['shap'] = {
                            'top_positive_features': top_features['positive'],
                            'top_negative_features': top_features['negative']
                        }
                
                elif explainer_name == 'lime':
                    # LIME explanation would go here
                    pass
                
            except Exception as e:
                print(f"Warning: Failed to generate {explainer_name} explanation: {e}")
        
        # Add rule-based explanations
        explanations['explanations']['rule_based'] = self._generate_rule_based_explanation(
            user_features, product_features, model_prediction
        )
        
        return explanations
    
    def _get_top_features(
        self, 
        shap_values: np.ndarray, 
        feature_names: List[str], 
        top_k: int = 5
    ) -> Dict[str, List[Tuple[str, float]]]:
        """Get top positive and negative features from SHAP values"""
        
        feature_importance = list(zip(feature_names, shap_values))
        
        # Sort by importance
        positive_features = sorted(
            [(name, val) for name, val in feature_importance if val > 0],
            key=lambda x: x[1], reverse=True
        )[:top_k]
        
        negative_features = sorted(
            [(name, val) for name, val in feature_importance if val < 0],
            key=lambda x: x[1]
        )[:top_k]
        
        return {
            'positive': positive_features,
            'negative': negative_features
        }
    
    def _generate_rule_based_explanation(
        self, 
        user_features: np.ndarray,
        product_features: np.ndarray,
        prediction: float
    ) -> Dict[str, Any]:
        """Generate rule-based explanations"""
        
        explanations = {
            'prediction_category': 'high' if prediction > 0.7 else 'medium' if prediction > 0.3 else 'low',
            'key_factors': [],
            'recommendation_reasoning': []
        }
        
        # Example rule-based logic (would be customized based on domain knowledge)
        if len(user_features) > 5:  # Assuming we have enough features
            age_normalized = user_features[0] if len(user_features) > 0 else 0
            income_normalized = user_features[1] if len(user_features) > 1 else 0
            engagement_score = user_features[2] if len(user_features) > 2 else 0
            
            if age_normalized > 0.5:  # Older user
                explanations['key_factors'].append("Mature customer profile")
            
            if income_normalized > 0.7:  # High income
                explanations['key_factors'].append("High income segment")
                explanations['recommendation_reasoning'].append("Premium products suitable for high-income customers")
            
            if engagement_score > 0.8:  # High engagement
                explanations['key_factors'].append("Highly engaged customer")
                explanations['recommendation_reasoning'].append("Active user likely to adopt new products")
        
        if len(product_features) > 2:  # Product features available
            product_risk = product_features[0] if len(product_features) > 0 else 0
            product_reward = product_features[1] if len(product_features) > 1 else 0
            
            if product_reward > 0.6:
                explanations['recommendation_reasoning'].append("High reward value product")
            
            if product_risk < 0.3:
                explanations['recommendation_reasoning'].append("Low-risk product suitable for customer profile")
        
        return explanations
    
    def generate_explanation_report(
        self, 
        recommendations: List[Dict],
        detailed: bool = True
    ) -> Dict[str, Any]:
        """Generate comprehensive explanation report for multiple recommendations"""
        
        report = {
            'summary': {
                'total_recommendations': len(recommendations),
                'explanation_methods_used': list(self.explainers.keys()),
                'timestamp': pd.Timestamp.now().isoformat()
            },
            'detailed_explanations': recommendations if detailed else [],
            'aggregate_insights': {}
        }
        
        # Aggregate insights
        if recommendations:
            # Most common positive factors
            all_positive_factors = []
            all_reasoning = []
            
            for rec in recommendations:
                if 'explanations' in rec:
                    if 'rule_based' in rec['explanations']:
                        rule_based = rec['explanations']['rule_based']
                        all_positive_factors.extend(rule_based.get('key_factors', []))
                        all_reasoning.extend(rule_based.get('recommendation_reasoning', []))
            
            # Count frequency of factors
            from collections import Counter
            factor_counts = Counter(all_positive_factors)
            reasoning_counts = Counter(all_reasoning)
            
            report['aggregate_insights'] = {
                'most_common_factors': dict(factor_counts.most_common(5)),
                'most_common_reasoning': dict(reasoning_counts.most_common(5))
            }
        
        return report
    
    def visualize_explanations(
        self, 
        explanations: Dict[str, Any],
        save_path: str = None
    ) -> plt.Figure:
        """Create visualization of explanations"""
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(f"Recommendation Explanation for User {explanations['user_id']}", fontsize=16)
        
        # Plot 1: Prediction confidence
        ax1 = axes[0, 0]
        prediction_score = explanations['prediction_score']
        colors = ['red' if prediction_score < 0.3 else 'orange' if prediction_score < 0.7 else 'green']
        ax1.bar(['Recommendation Score'], [prediction_score], color=colors)
        ax1.set_ylim(0, 1)
        ax1.set_title('Prediction Confidence')
        ax1.set_ylabel('Score')
        
        # Plot 2: Top positive factors (if available)
        ax2 = axes[0, 1]
        if 'shap' in explanations['explanations']:
            shap_data = explanations['explanations']['shap']
            if 'top_positive_features' in shap_data and shap_data['top_positive_features']:
                features, values = zip(*shap_data['top_positive_features'][:5])
                ax2.barh(features, values, color='green', alpha=0.7)
                ax2.set_title('Top Positive Factors (SHAP)')
        else:
            ax2.text(0.5, 0.5, 'SHAP explanations\nnot available', 
                    ha='center', va='center', transform=ax2.transAxes)
            ax2.set_title('SHAP Analysis')
        
        # Plot 3: Rule-based insights
        ax3 = axes[1, 0]
        if 'rule_based' in explanations['explanations']:
            rule_based = explanations['explanations']['rule_based']
            factors = rule_based.get('key_factors', [])[:5]
            if factors:
                y_pos = range(len(factors))
                ax3.barh(y_pos, [1] * len(factors), color='blue', alpha=0.7)
                ax3.set_yticks(y_pos)
                ax3.set_yticklabels(factors)
                ax3.set_title('Key Customer Factors')
            else:
                ax3.text(0.5, 0.5, 'No rule-based\nfactors identified', 
                        ha='center', va='center', transform=ax3.transAxes)
        
        # Plot 4: Recommendation reasoning
        ax4 = axes[1, 1]
        if 'rule_based' in explanations['explanations']:
            reasoning = explanations['explanations']['rule_based'].get('recommendation_reasoning', [])
            if reasoning:
                reasoning_text = '\n'.join([f"• {r}" for r in reasoning[:3]])
                ax4.text(0.05, 0.95, reasoning_text, transform=ax4.transAxes, 
                        verticalalignment='top', fontsize=10, wrap=True)
                ax4.set_title('Recommendation Reasoning')
                ax4.axis('off')
            else:
                ax4.text(0.5, 0.5, 'No reasoning\navailable', 
                        ha='center', va='center', transform=ax4.transAxes)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig

class ModelPerformanceExplainer:
    """
    Explain overall model performance and behavior
    """
    
    def __init__(self):
        self.performance_metrics = {}
        self.feature_analysis = {}
        
    def analyze_feature_importance_stability(
        self, 
        model, 
        X_train: np.ndarray, 
        y_train: np.ndarray,
        feature_names: List[str],
        n_bootstrap: int = 100
    ) -> pd.DataFrame:
        """Analyze stability of feature importance across bootstrap samples"""
        
        importance_scores = []
        
        for i in range(n_bootstrap):
            # Bootstrap sample
            n_samples = X_train.shape[0]
            bootstrap_idx = np.random.choice(n_samples, n_samples, replace=True)
            X_bootstrap = X_train[bootstrap_idx]
            y_bootstrap = y_train[bootstrap_idx]
            
            # Train model on bootstrap sample
            model_copy = type(model)(**model.get_params() if hasattr(model, 'get_params') else {})
            model_copy.fit(X_bootstrap, y_bootstrap)
            
            # Get feature importance
            if hasattr(model_copy, 'feature_importances_'):
                importance = model_copy.feature_importances_
            else:
                # Use permutation importance as fallback
                perm_importance = permutation_importance(
                    model_copy, X_bootstrap, y_bootstrap, n_repeats=5, random_state=42
                )
                importance = perm_importance.importances_mean
            
            importance_scores.append(importance)
        
        # Calculate statistics
        importance_array = np.array(importance_scores)
        
        stability_df = pd.DataFrame({
            'feature': feature_names,
            'mean_importance': importance_array.mean(axis=0),
            'std_importance': importance_array.std(axis=0),
            'cv_importance': importance_array.std(axis=0) / (importance_array.mean(axis=0) + 1e-8),
            'min_importance': importance_array.min(axis=0),
            'max_importance': importance_array.max(axis=0)
        })
        
        # Sort by mean importance
        stability_df = stability_df.sort_values('mean_importance', ascending=False)
        
        return stability_df
    
    def create_performance_dashboard(
        self, 
        model_metrics: Dict[str, float],
        feature_importance: pd.DataFrame,
        save_path: str = None
    ) -> plt.Figure:
        """Create comprehensive performance dashboard"""
        
        fig = plt.figure(figsize=(20, 12))
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # Model metrics
        ax1 = fig.add_subplot(gs[0, 0])
        metrics_names = list(model_metrics.keys())
        metrics_values = list(model_metrics.values())
        colors = plt.cm.viridis(np.linspace(0, 1, len(metrics_names)))
        bars = ax1.bar(metrics_names, metrics_values, color=colors)
        ax1.set_title('Model Performance Metrics')
        ax1.set_ylabel('Score')
        plt.setp(ax1.get_xticklabels(), rotation=45, ha='right')
        
        # Add value labels on bars
        for bar, value in zip(bars, metrics_values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{value:.3f}', ha='center', va='bottom')
        
        # Feature importance
        ax2 = fig.add_subplot(gs[0, 1:3])
        top_features = feature_importance.head(15)
        ax2.barh(range(len(top_features)), top_features['mean_importance'], 
                color='skyblue', alpha=0.7)
        ax2.set_yticks(range(len(top_features)))
        ax2.set_yticklabels(top_features['feature'])
        ax2.set_title('Top 15 Feature Importance')
        ax2.set_xlabel('Importance Score')
        
        # Feature importance stability
        ax3 = fig.add_subplot(gs[0, 3])
        stability_scores = feature_importance.head(10)['cv_importance']
        ax3.scatter(range(len(stability_scores)), stability_scores, alpha=0.7)
        ax3.set_title('Feature Importance Stability\n(CV = Std/Mean)')
        ax3.set_xlabel('Top 10 Features')
        ax3.set_ylabel('Coefficient of Variation')
        
        # Feature importance distribution
        ax4 = fig.add_subplot(gs[1, :2])
        ax4.hist(feature_importance['mean_importance'], bins=30, alpha=0.7, color='green')
        ax4.set_title('Distribution of Feature Importance')
        ax4.set_xlabel('Importance Score')
        ax4.set_ylabel('Frequency')
        
        # Feature correlation with importance
        ax5 = fig.add_subplot(gs[1, 2:])
        scatter = ax5.scatter(
            feature_importance['mean_importance'], 
            feature_importance['std_importance'],
            c=feature_importance['cv_importance'], 
            cmap='viridis', 
            alpha=0.7
        )
        ax5.set_xlabel('Mean Importance')
        ax5.set_ylabel('Std Importance')
        ax5.set_title('Feature Importance vs Stability')
        plt.colorbar(scatter, ax=ax5, label='CV')
        
        # Model complexity analysis
        ax6 = fig.add_subplot(gs[2, :])
        # This would show learning curves, validation curves, etc.
        ax6.text(0.5, 0.5, 'Model Complexity Analysis\n(Learning curves, validation curves, etc.)', 
                ha='center', va='center', transform=ax6.transAxes, fontsize=12)
        ax6.set_title('Model Complexity & Generalization')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig

# Example usage
if __name__ == '__main__':
    print("🔍 Advanced Explainable AI System for Recommendations")
    
    # Create sample data for demonstration
    np.random.seed(42)
    n_samples = 1000
    n_features = 20
    
    feature_names = [
        'age', 'income', 'tenure', 'balance', 'engagement_score',
        'risk_score', 'product_affinity', 'channel_preference', 'seasonal_factor',
        'transaction_frequency', 'credit_utilization', 'investment_portfolio',
        'insurance_coverage', 'loan_history', 'savings_rate',
        'mobile_usage', 'branch_visits', 'call_center_interactions',
        'social_media_activity', 'referral_score'
    ]
    
    X = np.random.randn(n_samples, n_features)
    y = (X[:, 0] + X[:, 1] - X[:, 2] + np.random.randn(n_samples) * 0.1 > 0).astype(int)
    
    # Train a simple model for demonstration
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    print("✅ Sample model trained")
    
    # Initialize explainers
    shap_explainer = SHAPExplainer(model, X_train, feature_names)
    shap_explainer.initialize_explainer('tree')
    
    # Generate explanations
    shap_values = shap_explainer.explain_predictions(X_test[:10])
    
    print("✅ SHAP explanations generated")
    
    # Create recommendation explainer
    rec_explainer = RecommendationExplainer()
    rec_explainer.add_explainer('shap', shap_explainer)
    rec_explainer.feature_names = feature_names
    
    # Generate sample explanation
    sample_explanation = rec_explainer.explain_recommendation(
        user_features=X_test[0][:10],
        product_features=X_test[0][10:],
        model_prediction=model.predict_proba(X_test[0:1])[0][1],
        user_id="user_123",
        product_id="product_456"
    )
    
    print("✅ Sample recommendation explanation generated")
    print(f"📊 Prediction score: {sample_explanation['prediction_score']:.3f}")
    
    # Performance analysis
    perf_explainer = ModelPerformanceExplainer()
    
    # Calculate sample metrics
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    y_pred = model.predict(X_test)
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred),
        'recall': recall_score(y_test, y_pred),
        'f1_score': f1_score(y_test, y_pred)
    }
    
    # Feature importance stability
    importance_stability = perf_explainer.analyze_feature_importance_stability(
        model, X_train, y_train, feature_names, n_bootstrap=50
    )
    
    print("✅ Feature importance stability analysis completed")
    print(f"📈 Most stable feature: {importance_stability.iloc[0]['feature']}")
    print(f"📉 Least stable feature: {importance_stability.iloc[-1]['feature']}")
    
    print("\n🎯 Explainable AI System Ready!")
    print("🔧 Features available:")
    print("   ✓ SHAP explanations (global & local)")
    print("   ✓ LIME explanations (local)")
    print("   ✓ Deep learning explanations (Captum)")
    print("   ✓ Rule-based explanations")
    print("   ✓ Feature importance stability analysis")
    print("   ✓ Performance dashboards")
    print("   ✓ Visual explanation reports")