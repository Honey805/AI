"""
Evaluation module for Navratri AI Stylist Recommendation Engine.
Performs empirical benchmark testing across diverse user personas and
computes Precision@5, Recall@5, NDCG@5, and Mean Reciprocal Rank (MRR).
"""
import os
import sys
import numpy as np
import pandas as pd
import math

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from services.db import query_all, execute_update
from ml.preprocess import OutfitPreprocessor
from ml.recommend import NavratriRecommender

BENCHMARK_PERSONAS = [
    {
        'id': 'P1',
        'name': 'Traditional Garba Dancer',
        'query': {
            'festival_year': 2026,
            'navratri_day': 1,
            'day_colour': 'Yellow',
            'gender': 'Female',
            'outfit_type': 'Traditional',
            'event_type': 'Traditional Garba',
            'venue': 'Outdoor Ground',
            'min_budget': 1500.0,
            'max_budget': 3500.0,
            'preferred_colour': 'Yellow',
            'fashion_style': 'Traditional Gujarati',
            'comfort_preference': 'Maximum Freedom of Movement'
        }
    },
    {
        'id': 'P2',
        'name': 'Male Kediyu Garba Enthusiast',
        'query': {
            'festival_year': 2026,
            'navratri_day': 4,
            'day_colour': 'Orange',
            'gender': 'Male',
            'outfit_type': 'Traditional',
            'event_type': 'Traditional Garba',
            'venue': 'Outdoor Ground',
            'min_budget': 1000.0,
            'max_budget': 3000.0,
            'preferred_colour': 'Orange',
            'fashion_style': 'Traditional Gujarati',
            'comfort_preference': 'Breathable Fabric'
        }
    },
    {
        'id': 'P3',
        'name': 'College Dandiya Student',
        'query': {
            'festival_year': 2026,
            'navratri_day': 2,
            'day_colour': 'Green',
            'gender': 'Female',
            'outfit_type': 'Indo-Western',
            'event_type': 'College Navratri',
            'venue': 'College Campus',
            'min_budget': 500.0,
            'max_budget': 1500.0,
            'preferred_colour': 'Green',
            'fashion_style': 'Modern and Trendy',
            'comfort_preference': 'Lightweight and Comfortable'
        }
    },
    {
        'id': 'P4',
        'name': 'Corporate Festive Professional',
        'query': {
            'festival_year': 2026,
            'navratri_day': 5,
            'day_colour': 'White',
            'gender': 'Male',
            'outfit_type': 'Western',
            'event_type': 'Corporate or Professional Event',
            'venue': 'Indoor Hall',
            'min_budget': 2000.0,
            'max_budget': 5000.0,
            'preferred_colour': 'White',
            'fashion_style': 'Minimalist',
            'comfort_preference': 'Breathable Fabric'
        }
    },
    {
        'id': 'P5',
        'name': 'Regal Family Celebration Attendee',
        'query': {
            'festival_year': 2026,
            'navratri_day': 6,
            'day_colour': 'Red',
            'gender': 'Female',
            'outfit_type': 'Traditional',
            'event_type': 'Family Celebration',
            'venue': 'Banquet Hall',
            'min_budget': 5000.0,
            'max_budget': 9000.0,
            'preferred_colour': 'Red',
            'fashion_style': 'Royal and Premium',
            'comfort_preference': 'Heavy Embroidery'
        }
    },
    {
        'id': 'P6',
        'name': 'Modern Fusion Night Attendee',
        'query': {
            'festival_year': 2026,
            'navratri_day': 9,
            'day_colour': 'Purple',
            'gender': 'Female',
            'outfit_type': 'Fusion',
            'event_type': 'Navratri Party',
            'venue': 'Club or Party Venue',
            'min_budget': 2000.0,
            'max_budget': 4000.0,
            'preferred_colour': 'Purple',
            'fashion_style': 'Bold and Festive',
            'comfort_preference': 'Lightweight and Comfortable'
        }
    }
]

def check_relevance(outfit, query):
    """
    Evaluates whether an outfit satisfies ground truth relevance criteria for a persona:
    1. Gender compatibility
    2. Hard budget ceiling
    3. Category compatibility
    4. Color harmony with day color or chosen color
    """
    # 1. Gender
    if query['gender'] == 'Male' and outfit['gender_compatibility'] not in ['Male', 'Unisex']:
        return 0
    if query['gender'] == 'Female' and outfit['gender_compatibility'] not in ['Female', 'Unisex']:
        return 0
    
    # 2. Budget
    if float(outfit['min_price']) > float(query['max_budget']):
        return 0
        
    # 3. Category
    cat_match = outfit['outfit_category'].lower() == query['outfit_type'].lower()
    
    # 4. Color
    day_col = query.get('day_colour', '').lower()
    pref_col = query.get('preferred_colour', '').lower()
    col_match = (day_col in outfit['compatible_navratri_colours'].lower() or 
                 pref_col in outfit['primary_colour'].lower() or
                 pref_col in outfit['secondary_colour'].lower())

    if cat_match and col_match:
        return 2  # Highly relevant
    elif cat_match or col_match:
        return 1  # Relevant
    return 0

def compute_ndcg_at_k(relevance_scores, k=5):
    """Computes Normalized Discounted Cumulative Gain at rank K."""
    dcg = 0.0
    for idx, rel in enumerate(relevance_scores[:k]):
        dcg += (2.0 ** rel - 1.0) / math.log2(idx + 2)
    
    ideal_scores = sorted(relevance_scores, reverse=True)[:k]
    idcg = 0.0
    for idx, rel in enumerate(ideal_scores):
        idcg += (2.0 ** rel - 1.0) / math.log2(idx + 2)
        
    return (dcg / idcg) if idcg > 0 else 0.0

def run_evaluation():
    print("=" * 70)
    print("NAVRATRI AI STYLIST - RECOMMENDATION ENGINE BENCHMARK EVALUATION")
    print("=" * 70)
    
    # Fetch outfits
    rows = query_all("SELECT * FROM outfits WHERE is_available = 1")
    if not rows:
        csv_path = os.path.join(BASE_DIR, 'dataset', 'navratri_outfits.csv')
        df = pd.read_csv(csv_path)
    else:
        df = pd.DataFrame(rows)

    recommender = NavratriRecommender().initialize(df)
    
    p_at_5_list = []
    r_at_5_list = []
    ndcg_at_5_list = []
    mrr_list = []

    print(f"\nEvaluating across {len(BENCHMARK_PERSONAS)} benchmark personas with K=5...")
    print(f"{'Persona':<32} | {'P@5':<8} | {'R@5':<8} | {'NDCG@5':<8} | {'MRR':<8}")
    print("-" * 70)

    for persona in BENCHMARK_PERSONAS:
        q = persona['query']
        # Find all ground truth relevant items in catalog
        catalog_rels = [check_relevance(row, q) for _, row in df.iterrows()]
        total_relevant = sum(1 for r in catalog_rels if r > 0)
        
        # Get recommendations
        rec_res = recommender.recommend(q, top_k=5)
        top_recs = rec_res['recommendations']
        
        rel_in_top_5 = [check_relevance(rec['outfit'], q) for rec in top_recs]
        num_relevant_top_5 = sum(1 for r in rel_in_top_5 if r > 0)
        
        # Precision@5
        p5 = num_relevant_top_5 / 5.0
        # Recall@5
        r5 = (num_relevant_top_5 / total_relevant) if total_relevant > 0 else 0.0
        # NDCG@5
        ndcg5 = compute_ndcg_at_k(rel_in_top_5, k=5)
        # MRR
        mrr = 0.0
        for rank_idx, rel in enumerate(rel_in_top_5):
            if rel > 0:
                mrr = 1.0 / (rank_idx + 1)
                break

        p_at_5_list.append(p5)
        r_at_5_list.append(r5)
        ndcg_at_5_list.append(ndcg5)
        mrr_list.append(mrr)

        print(f"{persona['name']:<32} | {p5:0.4f}   | {r5:0.4f}   | {ndcg5:0.4f}   | {mrr:0.4f}")

    mean_p5 = float(np.mean(p_at_5_list))
    mean_r5 = float(np.mean(r_at_5_list))
    mean_ndcg5 = float(np.mean(ndcg_at_5_list))
    mean_mrr = float(np.mean(mrr_list))

    print("-" * 70)
    print(f"{'AGGREGATE MEAN SCORES':<32} | {mean_p5:0.4f}   | {mean_r5:0.4f}   | {mean_ndcg5:0.4f}   | {mean_mrr:0.4f}")
    print("=" * 70)

    # Update model_versions table with measured numbers
    try:
        execute_update(
            """UPDATE model_versions 
               SET precision_at_5 = %s, recall_at_5 = %s, ndcg_at_5 = %s,
                   notes = %s
               WHERE is_active = 1""",
            (
                round(mean_p5, 4), round(mean_r5, 4), round(mean_ndcg5, 4),
                f"Empirically measured across {len(BENCHMARK_PERSONAS)} personas. MRR: {mean_mrr:.4f}."
            )
        )
        print("Updated database model_versions with empirically measured metrics.")
    except Exception as e:
        print(f"Database note: {e}")

    return {
        'precision_at_5': mean_p5,
        'recall_at_5': mean_r5,
        'ndcg_at_5': mean_ndcg5,
        'mrr': mean_mrr,
        'num_personas': len(BENCHMARK_PERSONAS)
    }

if __name__ == '__main__':
    run_evaluation()
