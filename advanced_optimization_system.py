import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
import pickle
import optuna
from sklearn.model_selection import cross_val_score, StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.ensemble import RandomForestClassifier, StackingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import xgboost as xgb
import lightgbm as lgb
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class AdvancedFeatureEngineer:
    """Advanced feature engineering with automated feature generation"""
    
    def __init__(self):
        self.feature_generators = []
        self.generated_features = []
        
    def add_polynomial_features(self, degree: int = 2):
        """Add polynomial features"""
        from sklearn.preprocessing import PolynomialFeatures
        poly = PolynomialFeatures(degree=degree, interaction_only=True, include_bias=False)
        self.feature_generators.append(('polynomial', poly))
        
    def add_clustering_features(self, n_clusters: List[int] = [5, 10]):
        """Add clustering-based features"""
        from sklearn.cluster import KMeans
        
        def generate_clusters(X):
            X_clusters = X.copy()
            for k in n_clusters:
                if X.shape[0] > k:
                    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                    cluster_labels = kmeans.fit_predict(X)
                    X_clusters = np.column_stack([X_clusters, cluster_labels])
            return X_clusters
        
        self.feature_generators.append(('clustering', generate_clusters))
    
    def generate_features(self, X: np.ndarray, y: np.ndarray = None) -> np.ndarray:
        """Generate all features"""
        X_transformed = X.copy()
        
        for name, generator in self.feature_generators:
            try:
                if name == 'polynomial':
                    X_new = generator.fit_transform(X_transformed)
                elif name == 'clustering':
                    X_new = generator(X_transformed)
                else:
                    continue
                
                X_transformed = X_new
                self.generated_features.append(name)
                
            except Exception as e:
                print(f"Warning: Failed to generate {name} features: {e}")
        
        return X_transformed
    
    def select_features(self, X: np.ndarray, y: np.ndarray, k: int = 50) -> Tuple[np.ndarray, np.ndarray]:
        """Feature selection using mutual information"""
        selector = SelectKBest(score_func=mutual_info_classif, k=min(k, X.shape[1]))
        X_selected = selector.fit_transform(X, y)
        selected_features = selector.get_support()
        return X_selected, selected_features

class HyperparameterOptimizer:
    """Advanced hyperparameter optimization using Optuna"""
    
    def optimize_with_optuna(
        self, 
        model_class, 
        param_space: Dict,
        X_train: np.ndarray,
        y_train: np.ndarray,
        cv_folds: int = 5,
        n_trials: int = 50
    ) -> Dict[str, Any]:
        """Optimize using Optuna"""
        
        def objective(trial):
            params = {}
            for param_name, param_config in param_space.items():
                if param_config['type'] == 'int':
                    params[param_name] = trial.suggest_int(
                        param_name, param_config['low'], param_config['high']
                    )
                elif param_config['type'] == 'float':
                    params[param_name] = trial.suggest_float(
                        param_name, param_config['low'], param_config['high'],
                        log=param_config.get('log', False)
                    )
                elif param_config['type'] == 'categorical':
                    params[param_name] = trial.suggest_categorical(
                        param_name, param_config['choices']
                    )
            
            try:
                model = model_class(**params)
                scores = cross_val_score(
                    model, X_train, y_train, 
                    cv=StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=42),
                    scoring='roc_auc'
                )
                return scores.mean()
            except:
                return 0.0
        
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=n_trials)
        
        return {
            'best_params': study.best_params,
            'best_score': study.best_value,
            'n_trials': len(study.trials)
        }

class AutoMLPipeline:
    """Complete AutoML pipeline with optimization"""
    
    def __init__(self):
        self.feature_engineer = AdvancedFeatureEngineer()
        self.hyperopt = HyperparameterOptimizer()
        self.best_model = None
        self.best_score = 0
        self.model_configs = self._get_model_configs()
    
    def _get_model_configs(self) -> Dict[str, Dict]:
        """Get model configurations"""
        return {
            'random_forest': {
                'model': RandomForestClassifier(random_state=42),
                'param_space': {
                    'n_estimators': {'type': 'int', 'low': 50, 'high': 300},
                    'max_depth': {'type': 'int', 'low': 3, 'high': 15},
                    'min_samples_split': {'type': 'int', 'low': 2, 'high': 20}
                }
            },
            'xgboost': {
                'model': xgb.XGBClassifier(random_state=42, eval_metric='logloss'),
                'param_space': {
                    'n_estimators': {'type': 'int', 'low': 50, 'high': 300},
                    'max_depth': {'type': 'int', 'low': 3, 'high': 8},
                    'learning_rate': {'type': 'float', 'low': 0.01, 'high': 0.3, 'log': True}
                }
            },
            'lightgbm': {
                'model': lgb.LGBMClassifier(random_state=42, verbose=-1),
                'param_space': {
                    'n_estimators': {'type': 'int', 'low': 50, 'high': 300},
                    'max_depth': {'type': 'int', 'low': 3, 'high': 8},
                    'learning_rate': {'type': 'float', 'low': 0.01, 'high': 0.3, 'log': True}
                }
            }
        }
    
    def run_automl(
        self,
        X: np.ndarray,
        y: np.ndarray,
        test_size: float = 0.2,
        optimization_budget: int = 50
    ) -> Dict[str, Any]:
        """Run complete AutoML pipeline"""
        
        print("🚀 Starting AutoML Pipeline...")
        start_time = datetime.now()
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Feature Engineering
        print("🔧 Feature Engineering...")
        self.feature_engineer.add_polynomial_features(degree=2)
        self.feature_engineer.add_clustering_features()
        
        X_train_fe = self.feature_engineer.generate_features(X_train, y_train)
        X_test_fe = self.feature_engineer.generate_features(X_test)
        
        # Feature selection
        X_train_selected, selected_features = self.feature_engineer.select_features(
            X_train_fe, y_train, k=min(50, X_train_fe.shape[1])
        )
        X_test_selected = X_test_fe[:, selected_features]
        
        print(f"✅ Features: {X.shape[1]} → {X_train_selected.shape[1]}")
        
        # Model Optimization
        model_results = {}
        optimized_models = []
        
        for model_name, config in self.model_configs.items():
            print(f"🎯 Optimizing {model_name}...")
            
            try:
                opt_result = self.hyperopt.optimize_with_optuna(
                    config['model'].__class__,
                    config['param_space'],
                    X_train_selected,
                    y_train,
                    n_trials=optimization_budget // len(self.model_configs)
                )
                
                # Train best model
                best_model = config['model'].__class__(**opt_result['best_params'])
                best_model.fit(X_train_selected, y_train)
                
                # Evaluate
                y_pred = best_model.predict(X_test_selected)
                y_pred_proba = best_model.predict_proba(X_test_selected)[:, 1]
                
                metrics = {
                    'accuracy': accuracy_score(y_test, y_pred),
                    'f1': f1_score(y_test, y_pred, average='weighted'),
                    'roc_auc': roc_auc_score(y_test, y_pred_proba)
                }
                
                model_results[model_name] = {
                    'model': best_model,
                    'metrics': metrics,
                    'params': opt_result['best_params']
                }
                
                optimized_models.append((model_name, best_model))
                print(f"   ✅ ROC-AUC = {metrics['roc_auc']:.4f}")
                
                if metrics['roc_auc'] > self.best_score:
                    self.best_score = metrics['roc_auc']
                    self.best_model = best_model
                
            except Exception as e:
                print(f"   ❌ {model_name} failed: {e}")
        
        # Create Ensemble
        ensemble_results = {}
        if len(optimized_models) > 1:
            print("🎭 Creating Ensemble...")
            
            # Stacking Ensemble
            try:
                stacking_model = StackingClassifier(
                    estimators=optimized_models,
                    final_estimator=LogisticRegression(),
                    cv=3
                )
                stacking_model.fit(X_train_selected, y_train)
                
                y_pred = stacking_model.predict(X_test_selected)
                y_pred_proba = stacking_model.predict_proba(X_test_selected)[:, 1]
                
                stacking_metrics = {
                    'accuracy': accuracy_score(y_test, y_pred),
                    'f1': f1_score(y_test, y_pred, average='weighted'),
                    'roc_auc': roc_auc_score(y_test, y_pred_proba)
                }
                
                ensemble_results['stacking'] = {
                    'model': stacking_model,
                    'metrics': stacking_metrics
                }
                
                print(f"   ✅ Stacking: ROC-AUC = {stacking_metrics['roc_auc']:.4f}")
                
                if stacking_metrics['roc_auc'] > self.best_score:
                    self.best_score = stacking_metrics['roc_auc']
                    self.best_model = stacking_model
                    
            except Exception as e:
                print(f"   ❌ Stacking failed: {e}")
        
        # Results
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        results = {
            'duration_seconds': duration,
            'models': model_results,
            'ensembles': ensemble_results,
            'best_score': self.best_score,
            'leaderboard': self._create_leaderboard(model_results, ensemble_results)
        }
        
        print(f"\n🎉 AutoML Completed in {duration:.1f}s!")
        print(f"🏆 Best Score: {self.best_score:.4f}")
        
        return results
    
    def _create_leaderboard(self, model_results: Dict, ensemble_results: Dict) -> pd.DataFrame:
        """Create performance leaderboard"""
        data = []
        
        for name, result in model_results.items():
            metrics = result['metrics']
            data.append({
                'model': name,
                'type': 'individual',
                'roc_auc': metrics['roc_auc'],
                'accuracy': metrics['accuracy'],
                'f1_score': metrics['f1']
            })
        
        for name, result in ensemble_results.items():
            metrics = result['metrics']
            data.append({
                'model': f"ensemble_{name}",
                'type': 'ensemble',
                'roc_auc': metrics['roc_auc'],
                'accuracy': metrics['accuracy'],
                'f1_score': metrics['f1']
            })
        
        df = pd.DataFrame(data)
        return df.sort_values('roc_auc', ascending=False)

# Example usage
if __name__ == '__main__':
    print("🚀 Advanced AutoML Optimization System")
    
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    n_features = 15
    
    X = np.random.randn(n_samples, n_features)
    y = (X[:, 0] + X[:, 1] - X[:, 2] + np.random.randn(n_samples) * 0.1 > 0).astype(int)
    
    print(f"📊 Dataset: {n_samples} samples, {n_features} features")
    
    # Run AutoML
    automl = AutoMLPipeline()
    results = automl.run_automl(X, y, optimization_budget=30)
    
    # Show results
    print("\n📊 Performance Leaderboard:")
    print(results['leaderboard'].round(4))
    
    print("\n✅ AutoML system ready for production!")