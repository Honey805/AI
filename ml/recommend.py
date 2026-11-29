"""
Recommendation Engine for Navratri AI Stylist.
Implements content-based filtering with multi-criteria weighted cosine similarity,
hard constraint filtering, explainable AI diagnostics, and accessory coordination.
"""
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from ml.preprocess import OutfitPreprocessor

ACCESSORY_PRICE_MAP = {
    'mojari': 650, 'juttis': 600, 'pheto': 450, 'kamarbandh': 400,
    'dandiya sticks': 250, 'jhumkas': 350, 'bangles': 300,
    'maang tikka': 350, 'potli': 400, 'necklace': 750,
    'earrings': 300, 'choker': 500, 'stole': 350, 'turban': 550,
    'chandbalis': 400, 'haathphool': 350, 'loafers': 950,
    'sandals': 750, 'heels': 900, 'watch': 1200, 'bracelet': 300,
    'brooch': 300, 'dupatta': 450, 'scarf': 350, 'clutch': 550,
    'minaudi': 650, 'danglers': 350, 'cuff': 350, 'belt': 350
}

def parse_accessories(acc_text):
    """Splits accessory string into structured items with consistent sample prices."""
    if not acc_text:
        return [], 0
    items = [a.strip() for a in str(acc_text).split(',') if a.strip()]
    res = []
    total_p = 0
    for item in items:
        item_lower = item.lower()
        cost = 350
        for k, v in ACCESSORY_PRICE_MAP.items():
            if k in item_lower:
                cost = v
                break
        res.append({'name': item, 'price': cost})
        total_p += cost
    return res, total_p

class NavratriRecommender:
    def __init__(self, preprocessor=None):
        self.preprocessor = preprocessor or OutfitPreprocessor()
        self.outfits_df = None
        self.feature_matrix = None
        self.slices = None

    def initialize(self, outfits_df):
        """Fits feature representations and builds outfit matrix."""
        self.outfits_df = outfits_df.copy().reset_index(drop=True)
        self.feature_matrix, self.slices = self.preprocessor.fit_transform(self.outfits_df)
        return self

    def _apply_hard_constraints(self, user_prefs):
        """
        Filters candidates based on availability, gender compatibility,
        selected outfit category, and maximum budget.
        """
        candidates = self.outfits_df.copy()

        # 1. Availability constraint
        if 'is_available' in candidates.columns:
            candidates = candidates[candidates['is_available'] == 1]

        # 2. Gender compatibility constraint
        user_gender = str(user_prefs.get('gender', 'Unisex') or 'Unisex').strip()
        if user_gender == 'Male':
            candidates = candidates[candidates['gender_compatibility'].isin(['Male', 'Unisex'])]
        elif user_gender == 'Female':
            candidates = candidates[candidates['gender_compatibility'].isin(['Female', 'Unisex'])]

        # 3. Outfit Category constraint
        user_category = str(user_prefs.get('outfit_type', '') or '').strip()
        if user_category and user_category.lower() not in ('all', 'any'):
            candidates = candidates[
                candidates['outfit_category'].fillna('').str.strip().str.lower() == user_category.lower()
            ]

        # 4. Maximum Budget constraint
        max_budget = float(user_prefs.get('max_budget', 100000.0))
        candidates = candidates[candidates['min_price'].astype(float) <= max_budget]

        return candidates

    def _compute_component_similarity(self, v_user_sub, v_item_sub):
        """Computes normalized cosine similarity between two sub-vectors."""
        norm_u = np.linalg.norm(v_user_sub)
        norm_i = np.linalg.norm(v_item_sub)
        if norm_u == 0.0 or norm_i == 0.0:
            return 0.0
        dot = np.dot(v_user_sub, v_item_sub)
        sim = float(dot / (norm_u * norm_i))
        return max(0.0, min(1.0, sim))

    def _compute_color_similarity(self, v_user_color, v_item_color):
        """
        Computes color similarity calibrated so a primary colour match yields 1.0,
        secondary accent match yields ~0.55-0.65, and compatible match yields ~0.25-0.35.
        """
        raw_sim = self._compute_component_similarity(v_user_color, v_item_color)
        if raw_sim == 0.0:
            return 0.0
        return min(1.0, raw_sim / 0.80)

    def _compute_budget_score(self, outfit_min, outfit_max, user_min, user_max):
        """Computes budget alignment score between outfit price range and user budget."""
        outfit_mid = (outfit_min + outfit_max) / 2.0
        user_mid = (user_min + user_max) / 2.0
        
        if outfit_min >= user_min and outfit_max <= user_max:
            return 1.0
        elif outfit_min <= user_max:
            diff = abs(outfit_mid - user_mid)
            score = 1.0 - (diff / (max(user_max, outfit_max) + 1.0))
            return max(0.2, min(0.95, score))
        else:
            return 0.0

    def _compute_optional_alignment(self, row, user_prefs):
        """
        Evaluates weather preference and optional Step-11 specs (fabric, embroidery, notes)
        as a bounded tie-breaking/refinement bonus and returns matching explanation reasons.
        """
        bonus = 0.0
        extra_reasons = []

        fabric = str(row.get('fabric_type', '') or '').lower()
        embroidery = str(row.get('embroidery_level', '') or '').lower()
        desc = str(row.get('description', '') or '').lower()
        accessories = str(row.get('recommended_accessories', '') or '').lower()

        # Weather preference alignment
        weather = str(user_prefs.get('weather_preference', '') or '').strip()
        if weather == 'Hot Weather':
            if any(k in fabric for k in ('cotton', 'mulmul', 'khadi', 'linen', 'rayon')):
                bonus += 0.03
                extra_reasons.append(f"Breathable {row.get('fabric_type')} weave stays comfortable in hot weather.")
        elif weather == 'Cool Weather':
            if any(k in fabric for k in ('silk', 'brocade', 'velvet', 'jacquard', 'chanderi')) or 'jacket' in str(row.get('outfit_name', '')).lower():
                bonus += 0.03
                extra_reasons.append(f"Rich {row.get('fabric_type')} construction suits cooler evening breezes.")
        elif weather == 'Rainy Conditions':
            if any(k in fabric for k in ('georgette', 'crepe', 'organza', 'satin', 'rayon')):
                bonus += 0.03
                extra_reasons.append(f"Quick-draping {row.get('fabric_type')} fabric handles damp evening conditions.")

        additional = user_prefs.get('additional_preferences') or {}
        if isinstance(additional, dict):
            pref_fabric = str(additional.get('preferred_fabric', '') or '').strip()
            if pref_fabric and pref_fabric.lower() in fabric:
                bonus += 0.06
                extra_reasons.append(f"Features your requested {row.get('fabric_type')} fabric.")

            pref_emb = str(additional.get('embroidery_preference', '') or '').strip()
            if pref_emb and pref_emb.lower() in embroidery:
                bonus += 0.05
                extra_reasons.append(f"Matches your '{row.get('embroidery_level')}' embroidery preference.")

            pref_footwear = str(additional.get('footwear_preference', '') or '').strip()
            if pref_footwear and pref_footwear.lower() in accessories:
                bonus += 0.02

            notes = str(additional.get('style_notes', '') or '').strip().lower()
            if notes:
                note_words = [w for w in notes.split() if len(w) >= 4]
                if any(w in desc or w in accessories or w in fabric or w in embroidery for w in note_words):
                    bonus += 0.03

        return bonus, extra_reasons

    def generate_explanation(self, outfit, user_prefs, component_scores, extra_reasons=None):
        """
        Generates transparent, data-backed reasons for the recommendation.
        """
        reasons = []

        # Category match
        if user_prefs.get('outfit_type') and str(outfit['outfit_category']).lower() == str(user_prefs['outfit_type']).lower():
            reasons.append(f"Directly matches your preferred '{outfit['outfit_category']}' outfit category.")
        else:
            reasons.append(f"Complements your preference as a versatile '{outfit['outfit_category']}' silhouette.")

        # Color match: prioritize explicit preferred_colour if selected, else official day_colour
        day_color = str(user_prefs.get('day_colour', '') or '').strip()
        pref_color = str(user_prefs.get('preferred_colour', '') or '').strip()
        secondary = str(outfit.get('secondary_colour', '') or '').strip()
        primary = str(outfit.get('primary_colour', '') or '').strip()
        compat = str(outfit.get('compatible_navratri_colours', '') or '').lower()
        accent_txt = f" with {secondary} accents" if secondary else ""

        if pref_color and pref_color.lower() != 'day colour':
            if pref_color.lower() in primary.lower():
                reasons.append(f"Direct primary colour match for your preferred {primary}{accent_txt}.")
            elif secondary and pref_color.lower() in secondary.lower():
                reasons.append(f"Incorporates your preferred {pref_color} as accent detailing on {primary}.")
            elif pref_color.lower() in compat:
                reasons.append(f"Harmonizes with your preferred {pref_color} palette featuring {primary}{accent_txt}.")
            else:
                reasons.append(f"Features festive {primary}{accent_txt} suited for Navratri celebrations.")
        elif day_color:
            if day_color.lower() in primary.lower():
                reasons.append(f"Honors Day {user_prefs.get('navratri_day', '')} ({day_color}) tradition directly in {primary}{accent_txt}.")
            elif day_color.lower() in compat:
                reasons.append(f"Honors Day {user_prefs.get('navratri_day', '')} ({day_color}) tradition featuring {primary}{accent_txt}.")
            else:
                reasons.append(f"Features festive {primary}{accent_txt} harmonious with Navratri celebrations.")

        # Budget match
        reasons.append(f"Fits within your budget at an estimated ₹{int(outfit['min_price']):,} - ₹{int(outfit['max_price']):,}.")

        # Event & Venue match
        event = str(user_prefs.get('event_type', '') or '').strip()
        venue = str(user_prefs.get('venue', '') or '').strip()
        if event and event.lower() in str(outfit.get('suitable_events', '') or '').lower():
            reasons.append(f"Specifically tailored for {event} with optimal movement.")
        if venue and venue.lower() in str(outfit.get('suitable_venues', '') or '').lower():
            reasons.append(f"Fabric weave ({outfit['fabric_type']}) and cut suit {venue} conditions.")

        # Style & Comfort match
        if user_prefs.get('fashion_style') and str(user_prefs['fashion_style']).lower() == str(outfit.get('fashion_style', '')).lower():
            reasons.append(f"Aligns with your '{outfit['fashion_style']}' fashion aesthetic.")
        if user_prefs.get('comfort_preference') and str(user_prefs['comfort_preference']).lower() == str(outfit.get('comfort_level', '')).lower():
            reasons.append(f"Matches your '{outfit['comfort_level']}' comfort preference.")

        if extra_reasons:
            reasons.extend(extra_reasons)

        return reasons

    def recommend(self, user_prefs, weights=None, top_k=5):
        """
        Executes multi-criteria recommendation ranking with explainable AI.
        """
        if self.outfits_df is None or len(self.outfits_df) == 0:
            return {'recommendations': [], 'total_matches': 0, 'empty_reason': 'Catalog is empty'}

        # 1. Apply hard constraints
        candidates = self._apply_hard_constraints(user_prefs)
        if len(candidates) == 0:
            cat_label = user_prefs.get('outfit_type', 'selected')
            return {
                'recommendations': [],
                'total_matches': 0,
                'empty_reason': (
                    f"No '{cat_label}' outfits found matching max budget of ₹{user_prefs.get('max_budget')} "
                    f"and gender '{user_prefs.get('gender')}'. Try expanding your budget range or selecting another category."
                )
            }

        # 2. Extract weights (fallback to default 25-20-20-15-10-10)
        w = {
            'color': float(weights.get('color_weight', 0.25)) if weights else 0.25,
            'category': float(weights.get('outfit_type_weight', 0.20)) if weights else 0.20,
            'budget': float(weights.get('budget_weight', 0.20)) if weights else 0.20,
            'event_venue': float(weights.get('event_venue_weight', 0.15)) if weights else 0.15,
            'style': float(weights.get('fashion_style_weight', 0.10)) if weights else 0.10,
            'comfort': float(weights.get('comfort_fabric_weight', 0.10)) if weights else 0.10
        }
        total_w = sum(w.values()) or 1.0

        # 3. Transform user query
        user_vec = self.preprocessor.transform_user_preferences(user_prefs)

        u_min = float(user_prefs.get('min_budget', 0.0))
        u_max = float(user_prefs.get('max_budget', 5000.0))
        user_gender = str(user_prefs.get('gender', 'Unisex') or 'Unisex').strip().lower()

        scored_items = []
        for orig_idx in candidates.index:
            row = self.outfits_df.iloc[orig_idx]
            item_vec = self.feature_matrix[orig_idx]

            # Component similarities
            s_color = self._compute_color_similarity(
                user_vec[self.slices['color']], item_vec[self.slices['color']]
            )
            s_cat = self._compute_component_similarity(
                user_vec[self.slices['category']], item_vec[self.slices['category']]
            )
            s_ev = self._compute_component_similarity(
                user_vec[self.slices['event_venue']], item_vec[self.slices['event_venue']]
            )
            s_style = self._compute_component_similarity(
                user_vec[self.slices['style']], item_vec[self.slices['style']]
            )
            s_comfort = self._compute_component_similarity(
                user_vec[self.slices['comfort']], item_vec[self.slices['comfort']]
            )
            s_budget = self._compute_budget_score(
                float(row['min_price']), float(row['max_price']), u_min, u_max
            )

            # Weighted combination
            base_composite = (
                (w['color'] * s_color) +
                (w['category'] * s_cat) +
                (w['budget'] * s_budget) +
                (w['event_venue'] * s_ev) +
                (w['style'] * s_style) +
                (w['comfort'] * s_comfort)
            ) / total_w

            # Weather & optional Step-11 refinement bonus
            opt_bonus, extra_reasons = self._compute_optional_alignment(row, user_prefs)
            composite_score = min(1.0, base_composite + opt_bonus)

            # Scale to realistic percentage (45.0 - 99.0)
            calibrated_score = round(min(99.0, max(45.0, (composite_score * 70.0) + 29.0)), 1)

            scores_dict = {
                'color': round(s_color * 100, 1),
                'category': round(s_cat * 100, 1),
                'budget': round(s_budget * 100, 1),
                'event_venue': round(s_ev * 100, 1),
                'style': round(s_style * 100, 1),
                'comfort': round(s_comfort * 100, 1)
            }

            explanations = self.generate_explanation(row, user_prefs, scores_dict, extra_reasons=extra_reasons)
            acc_list, acc_price = self._parse_accessories(row['recommended_accessories'], row['gender_compatibility'])

            # Tie-breaking keys: exact composite, exact color match, exact gender match
            exact_gender = 1 if str(row['gender_compatibility']).strip().lower() == user_gender else 0

            scored_items.append({
                'outfit': row.to_dict(),
                'compatibility_score': calibrated_score,
                '_sort_key': (round(composite_score, 6), round(s_color, 4), exact_gender),
                'component_scores': scores_dict,
                'explanations': explanations,
                'accessories': acc_list,
                'estimated_accessory_cost': acc_price,
                'total_bundle_cost': round(float(row['max_price']) + acc_price, 2)
            })

        # 4. Sort by exact composite score descending, then color & gender tie-breakers
        scored_items.sort(key=lambda x: x['_sort_key'], reverse=True)
        for item in scored_items:
            item.pop('_sort_key', None)

        top_results = scored_items[:top_k]

        return {
            'recommendations': top_results,
            'total_matches': len(candidates),
            'top_k_shown': len(top_results),
            'empty_reason': None if len(top_results) > 0 else 'No matching outfits'
        }

    def _parse_accessories(self, acc_text, gender=None):
        """Splits accessory string into structured cards with plausible sample prices."""
        return parse_accessories(acc_text)

    def find_similar(self, outfit_id, top_n=4):
        """Calculates cosine similarity between a target outfit and all other outfits."""
        if self.outfits_df is None:
            return []
        
        target_idx_list = self.outfits_df.index[self.outfits_df['id'] == outfit_id].tolist()
        if not target_idx_list:
            return []
        
        target_idx = target_idx_list[0]
        target_vec = self.feature_matrix[target_idx].reshape(1, -1)
        sim_scores = cosine_similarity(target_vec, self.feature_matrix)[0]

        similar_indices = []
        for idx, score in enumerate(sim_scores):
            if idx != target_idx and self.outfits_df.iloc[idx].get('is_available', 1) == 1:
                similar_indices.append((idx, score))

        similar_indices.sort(key=lambda x: x[1], reverse=True)
        results = []
        for idx, score in similar_indices[:top_n]:
            item = self.outfits_df.iloc[idx].to_dict()
            item['similarity_score'] = round(float(score) * 100, 1)
            results.append(item)
        return results
