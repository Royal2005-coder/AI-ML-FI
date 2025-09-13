import pandas as pd
import numpy as np
from personalized_credit_analysis import PersonalizedCreditAnalyzer
from datetime import datetime
import json
from typing import List, Dict, Any
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

class BatchCreditAnalyzer:
    """
    Batch analysis system for processing multiple customers
    and generating comprehensive credit reports
    """
    
    def __init__(self):
        self.analyzer = PersonalizedCreditAnalyzer()
        self.batch_results = []
        self.summary_statistics = {}
        
    def initialize(self):
        """Initialize the batch analyzer"""
        return self.analyzer.initialize()
    
    def analyze_customer_segment(self, segment_filter: Dict[str, Any], max_customers: int = 100) -> List[Dict]:
        """Analyze a specific customer segment"""
        print(f"🔍 Analyzing customer segment with filters: {segment_filter}")
        
        # Filter customers based on criteria
        customers_df = self.analyzer.customers_df.copy()
        
        # Apply filters
        if 'income_tier' in segment_filter:
            customers_df = customers_df[customers_df['income_tier'] == segment_filter['income_tier']]
        
        if 'age_range' in segment_filter:
            min_age, max_age = segment_filter['age_range']
            customers_df = customers_df[(customers_df['age'] >= min_age) & (customers_df['age'] <= max_age)]
        
        if 'occupation' in segment_filter:
            customers_df = customers_df[customers_df['occupation'] == segment_filter['occupation']]
        
        if 'tenure_years' in segment_filter:
            min_tenure = segment_filter['tenure_years']
            customers_df = customers_df[customers_df['tenure_years'] >= min_tenure]
        
        # Select random sample
        sample_customers = customers_df.sample(n=min(max_customers, len(customers_df)))
        customer_ids = sample_customers['user_id'].tolist()
        
        print(f"📊 Selected {len(customer_ids)} customers for analysis")
        
        # Analyze each customer
        segment_results = []
        for i, customer_id in enumerate(customer_ids):
            if i % 10 == 0:
                print(f"   Progress: {i+1}/{len(customer_ids)} customers analyzed")
            
            try:
                report = self.analyzer.generate_credit_insights(customer_id)
                if report:
                    segment_results.append(report)
            except Exception as e:
                print(f"   Warning: Failed to analyze customer {customer_id}: {e}")
        
        print(f"✅ Successfully analyzed {len(segment_results)} customers")
        return segment_results
    
    def generate_portfolio_recommendations(self, customer_results: List[Dict]) -> Dict[str, Any]:
        """Generate portfolio-level recommendations across customers"""
        
        # Aggregate statistics
        credit_scores = [r['credit_assessment']['overall_credit_score'] for r in customer_results]
        risk_levels = [r['credit_assessment']['risk_level'] for r in customer_results]
        portfolio_diversifications = [r['current_portfolio']['diversification_score'] for r in customer_results]
        
        # Product recommendation frequency
        all_recommendations = []
        for result in customer_results:
            for rec in result['product_recommendations']:
                all_recommendations.append(rec['category'])
        
        recommendation_frequency = pd.Series(all_recommendations).value_counts().to_dict()
        
        # Risk distribution
        risk_distribution = pd.Series(risk_levels).value_counts().to_dict()
        
        return {
            'segment_statistics': {
                'total_customers': len(customer_results),
                'average_credit_score': np.mean(credit_scores),
                'median_credit_score': np.median(credit_scores),
                'average_diversification': np.mean(portfolio_diversifications),
                'risk_distribution': risk_distribution
            },
            'top_product_opportunities': dict(list(recommendation_frequency.items())[:10]),
            'risk_insights': {
                'high_risk_percentage': (risk_distribution.get('High', 0) / len(customer_results)) * 100,
                'low_risk_percentage': (risk_distribution.get('Low', 0) / len(customer_results)) * 100
            }
        }
    
    def create_segment_visualization(self, customer_results: List[Dict], segment_name: str):
        """Create visualizations for customer segment analysis"""
        
        # Extract data for visualization
        credit_scores = [r['credit_assessment']['overall_credit_score'] for r in customer_results]
        risk_levels = [r['credit_assessment']['risk_level'] for r in customer_results]
        diversification_scores = [r['current_portfolio']['diversification_score'] for r in customer_results]
        
        # Create subplots
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle(f'Credit Analysis Dashboard - {segment_name}', fontsize=16, fontweight='bold')
        
        # 1. Credit Score Distribution
        axes[0, 0].hist(credit_scores, bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        axes[0, 0].axvline(np.mean(credit_scores), color='red', linestyle='--', 
                          label=f'Mean: {np.mean(credit_scores):.1f}')
        axes[0, 0].set_title('Credit Score Distribution')
        axes[0, 0].set_xlabel('Credit Score')
        axes[0, 0].set_ylabel('Number of Customers')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Risk Level Distribution
        risk_counts = pd.Series(risk_levels).value_counts()
        colors = {'Low': 'green', 'Medium': 'orange', 'High': 'red'}
        risk_colors = [colors.get(risk, 'gray') for risk in risk_counts.index]
        axes[0, 1].pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%', 
                      colors=risk_colors, startangle=90)
        axes[0, 1].set_title('Risk Level Distribution')
        
        # 3. Portfolio Diversification
        axes[1, 0].hist(diversification_scores, bins=15, alpha=0.7, color='lightgreen', edgecolor='black')
        axes[1, 0].axvline(np.mean(diversification_scores), color='red', linestyle='--',
                          label=f'Mean: {np.mean(diversification_scores):.1f}%')
        axes[1, 0].set_title('Portfolio Diversification Scores')
        axes[1, 0].set_xlabel('Diversification Score (%)')
        axes[1, 0].set_ylabel('Number of Customers')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. Credit Score vs Diversification Scatter
        axes[1, 1].scatter(credit_scores, diversification_scores, alpha=0.6, color='purple')
        axes[1, 1].set_title('Credit Score vs Portfolio Diversification')
        axes[1, 1].set_xlabel('Credit Score')
        axes[1, 1].set_ylabel('Diversification Score (%)')
        axes[1, 1].grid(True, alpha=0.3)
        
        # Add correlation
        correlation = np.corrcoef(credit_scores, diversification_scores)[0, 1]
        axes[1, 1].text(0.05, 0.95, f'Correlation: {correlation:.3f}', 
                       transform=axes[1, 1].transAxes, bbox=dict(boxstyle="round", facecolor='wheat'))
        
        plt.tight_layout()
        
        # Save the plot
        filename = f'credit_analysis_{segment_name.lower().replace(" ", "_")}.png'
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"📊 Visualization saved as: {filename}")
        
        return filename
    
    def generate_segment_report(self, segment_name: str, segment_filter: Dict, max_customers: int = 50):
        """Generate comprehensive segment analysis report"""
        print(f"\n🚀 GENERATING SEGMENT REPORT: {segment_name}")
        print("=" * 80)
        
        # Analyze segment
        customer_results = self.analyze_customer_segment(segment_filter, max_customers)
        
        if not customer_results:
            print(f"❌ No customers found for segment: {segment_name}")
            return None
        
        # Generate portfolio recommendations
        portfolio_analysis = self.generate_portfolio_recommendations(customer_results)
        
        # Create visualizations
        viz_filename = self.create_segment_visualization(customer_results, segment_name)
        
        # Compile comprehensive report
        report = {
            'segment_name': segment_name,
            'segment_filter': segment_filter,
            'analysis_timestamp': datetime.now().isoformat(),
            'customer_count': len(customer_results),
            'portfolio_analysis': portfolio_analysis,
            'visualization_file': viz_filename,
            'sample_customers': customer_results[:5],  # First 5 for detailed view
            'segment_insights': self._generate_segment_insights(portfolio_analysis),
            'recommendations': self._generate_segment_recommendations(portfolio_analysis)
        }
        
        # Save detailed report
        report_filename = f'segment_report_{segment_name.lower().replace(" ", "_")}.json'
        with open(report_filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"💾 Detailed report saved as: {report_filename}")
        
        # Display summary
        self._display_segment_summary(report)
        
        return report
    
    def _generate_segment_insights(self, portfolio_analysis: Dict) -> List[str]:
        """Generate insights for the segment"""
        insights = []
        stats = portfolio_analysis['segment_statistics']
        risk_insights = portfolio_analysis['risk_insights']
        
        # Credit score insights
        avg_score = stats['average_credit_score']
        if avg_score >= 70:
            insights.append("🟢 Segment shows strong creditworthiness with high average credit scores")
        elif avg_score >= 50:
            insights.append("🟡 Segment has moderate credit profiles with improvement opportunities")
        else:
            insights.append("🔴 Segment requires focused credit improvement strategies")
        
        # Risk insights
        high_risk_pct = risk_insights['high_risk_percentage']
        if high_risk_pct > 30:
            insights.append(f"⚠️ High risk concentration: {high_risk_pct:.1f}% of customers are high-risk")
        
        # Diversification insights
        avg_diversification = stats['average_diversification']
        if avg_diversification < 40:
            insights.append("📈 Significant portfolio diversification opportunities exist")
        
        return insights
    
    def _generate_segment_recommendations(self, portfolio_analysis: Dict) -> List[str]:
        """Generate recommendations for the segment"""
        recommendations = []
        top_products = portfolio_analysis['top_product_opportunities']
        risk_insights = portfolio_analysis['risk_insights']
        
        # Product recommendations
        if top_products:
            top_product = list(top_products.keys())[0]
            recommendations.append(f"🎯 Focus marketing efforts on {top_product} products - highest demand")
        
        # Risk-based recommendations
        if risk_insights['high_risk_percentage'] > 25:
            recommendations.append("🛡️ Implement enhanced risk management and monitoring for high-risk customers")
        
        if risk_insights['low_risk_percentage'] > 50:
            recommendations.append("💎 Develop premium product offerings for low-risk customer base")
        
        return recommendations
    
    def _display_segment_summary(self, report: Dict):
        """Display segment analysis summary"""
        stats = report['portfolio_analysis']['segment_statistics']
        
        print(f"\n📊 SEGMENT ANALYSIS SUMMARY:")
        print(f"   Segment: {report['segment_name']}")
        print(f"   Customers Analyzed: {stats['total_customers']}")
        print(f"   Average Credit Score: {stats['average_credit_score']:.1f}/100")
        print(f"   Average Diversification: {stats['average_diversification']:.1f}%")
        
        risk_dist = stats['risk_distribution']
        print(f"   Risk Distribution:")
        for risk_level, count in risk_dist.items():
            percentage = (count / stats['total_customers']) * 100
            print(f"     {risk_level}: {count} customers ({percentage:.1f}%)")
        
        print(f"\n💡 KEY INSIGHTS:")
        for insight in report['segment_insights']:
            print(f"   {insight}")
        
        print(f"\n🎯 RECOMMENDATIONS:")
        for rec in report['recommendations']:
            print(f"   {rec}")

def run_comprehensive_analysis():
    """Run comprehensive batch analysis across different customer segments"""
    print("🚀 COMPREHENSIVE CREDIT ANALYSIS SYSTEM")
    print("=" * 80)
    
    # Initialize batch analyzer
    batch_analyzer = BatchCreditAnalyzer()
    
    if not batch_analyzer.initialize():
        print("❌ Failed to initialize batch analyzer")
        return
    
    # Define customer segments for analysis
    segments = [
        {
            'name': 'High Income Millennials',
            'filter': {'income_tier': 'Affluent', 'age_range': (25, 35)},
            'max_customers': 30
        },
        {
            'name': 'Government Employees',
            'filter': {'occupation': 'GOV'},
            'max_customers': 40
        },
        {
            'name': 'Long Tenure Customers',
            'filter': {'tenure_years': 10},
            'max_customers': 35
        },
        {
            'name': 'Tech Professionals',
            'filter': {'occupation': 'TECH'},
            'max_customers': 30
        },
        {
            'name': 'Low Income Segment',
            'filter': {'income_tier': 'Low'},
            'max_customers': 50
        }
    ]
    
    # Analyze each segment
    all_reports = []
    for segment in segments:
        try:
            report = batch_analyzer.generate_segment_report(
                segment['name'], 
                segment['filter'], 
                segment['max_customers']
            )
            if report:
                all_reports.append(report)
        except Exception as e:
            print(f"❌ Failed to analyze segment {segment['name']}: {e}")
    
    # Generate overall summary
    print(f"\n🎉 COMPREHENSIVE ANALYSIS COMPLETED!")
    print(f"   Total Segments Analyzed: {len(all_reports)}")
    print(f"   Total Customers Processed: {sum(r['customer_count'] for r in all_reports)}")
    print(f"   Analysis Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Save master summary
    master_summary = {
        'analysis_timestamp': datetime.now().isoformat(),
        'total_segments': len(all_reports),
        'total_customers': sum(r['customer_count'] for r in all_reports),
        'segment_summaries': [
            {
                'name': r['segment_name'],
                'customer_count': r['customer_count'],
                'avg_credit_score': r['portfolio_analysis']['segment_statistics']['average_credit_score'],
                'visualization_file': r['visualization_file']
            }
            for r in all_reports
        ]
    }
    
    with open('master_credit_analysis_summary.json', 'w') as f:
        json.dump(master_summary, f, indent=2, default=str)
    
    print(f"💾 Master summary saved as: master_credit_analysis_summary.json")
    
    return all_reports

if __name__ == "__main__":
    run_comprehensive_analysis()