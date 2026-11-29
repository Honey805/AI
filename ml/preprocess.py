"""
Preprocessing and Feature Engineering Pipeline for Navratri AI Stylist.
Implements Scikit-learn based encoders, multi-hot feature representation,
numerical scalers, and user-to-item vector space mapping.
"""
import re
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

class OutfitPreprocessor:
    def __init__(self):
        self.scaler = MinMaxScaler()
        self.is_fitted = False
        
        # Vocabularies for multi-value categorical attributes
        self.colors_vocab = [
            'Yellow', 'Green', 'Grey', 'Orange', 'White', 'Red', 
            'Royal Blue', 'Pink', 'Purple', 'Black', 'Multicolour', 'Blue', 'Gold', 'Silver'
        ]
        self.events_vocab = [
            'Traditional Garba', 'Dandiya Night', 'College Navratri',
            'Family Celebration', 'Navratri Party', 'Corporate or Professional Event'
        ]
        self.venues_vocab = [
            'Indoor Hall', 'Outdoor Ground', 'Open-Air Festival',
            'College Campus', 'Banquet Hall', 'Club or Party Venue', 'Home Celebration'
        ]
        self.categories_vocab = ['Traditional', 'Indo-Western', 'Western', 'Fusion']
        self.styles_vocab = [
            'Simple and Elegant', 'Traditional Gujarati', 'Modern and Trendy',
            'Royal and Premium', 'Minimalist', 'Bold and Festive'
        ]
        self.comforts_vocab = [
            'Lightweight and Comfortable', 'Regular Comfort', 'Heavy Embroidery',
            'Breathable Fabric', 'Maximum Freedom of Movement'
        ]
        self.genders_vocab = ['Female', 'Male', 'Unisex']

    @staticmethod
    def _clean_str(value):
        if value is None:
            return ''
        if isinstance(value, float) and np.isnan(value):
            return ''
        s = str(value).strip()
        return '' if s.lower() in ('nan', 'none', 'null') else s

    def _encode_multilabel(self, items_list, vocab, exact_only=False):
        """Converts a comma-separated string or list into a multi-hot binary vector."""
        vec = np.zeros(len(vocab), dtype=np.float32)
        if not items_list:
            return vec
        if isinstance(items_list, str):
            tokens = [t.strip().lower() for t in items_list.split(',') if t.strip()]
        else:
            tokens = [self._clean_str(t).lower() for t in items_list if self._clean_str(t)]

        if not tokens:
            return vec

        for idx, word in enumerate(vocab):
            word_lower = word.lower()
            if exact_only:
                if any(token == word_lower for token in tokens):
                    vec[idx] = 1.0
            else:
                pattern = r'(?:^|\b)' + re.escape(word_lower) + r'(?:\b|$)'
                if any(token == word_lower or re.search(pattern, token) for token in tokens):
                    vec[idx] = 1.0
        return vec

    def _encode_single(self, value, vocab):
        """One-hot encodes a single categorical variable against vocabulary."""
        vec = np.zeros(len(vocab), dtype=np.float32)
        val_str = self._clean_str(value).lower()
        if not val_str:
            return vec
        for idx, word in enumerate(vocab):
            if word.lower() == val_str:
                vec[idx] = 1.0
                break
        return vec

    def _encode_outfit_colors(self, primary, secondary, compatible):
        """
        Encodes outfit colors with hierarchical importance:
        primary_colour (1.0) > secondary_colour (0.5) > compatible_navratri_colours (0.25).
        """
        v_primary = self._encode_multilabel(self._clean_str(primary), self.colors_vocab)
        v_secondary = self._encode_multilabel(self._clean_str(secondary), self.colors_vocab)
        v_compat = self._encode_multilabel(self._clean_str(compatible), self.colors_vocab)
        return np.maximum(v_primary * 1.0, np.maximum(v_secondary * 0.5, v_compat * 0.25)).astype(np.float32)

    def fit_transform(self, outfits_df):
        """
        Fits price scalers and generates multidimensional feature vectors for all outfits.
        Returns:
            feature_matrix: ndarray of shape (N, feature_dim)
            component_indices: dict mapping feature sub-domains to slice ranges
        """
        prices = outfits_df[['min_price', 'max_price']].astype(float).copy()
        prices['avg_price'] = (prices['min_price'] + prices['max_price']) / 2.0
        scaled_prices = self.scaler.fit_transform(prices)

        feature_rows = []
        for pos, (_, row) in enumerate(outfits_df.iterrows()):
            # 1. Color features (weighted hierarchy: primary > secondary > compatible)
            v_color = self._encode_outfit_colors(
                row.get('primary_colour', ''),
                row.get('secondary_colour', ''),
                row.get('compatible_navratri_colours', '')
            )
            
            # 2. Outfit Category
            v_cat = self._encode_single(row.get('outfit_category', ''), self.categories_vocab)
            
            # 3. Budget (scaled prices: min, max, avg)
            v_budget = scaled_prices[pos]
            
            # 4. Events & Venues
            v_event = self._encode_multilabel(self._clean_str(row.get('suitable_events', '')), self.events_vocab)
            v_venue = self._encode_multilabel(self._clean_str(row.get('suitable_venues', '')), self.venues_vocab)
            v_event_venue = np.concatenate([v_event, v_venue])
            
            # 5. Fashion Style
            v_style = self._encode_single(row.get('fashion_style', ''), self.styles_vocab)
            
            # 6. Comfort & Fabric
            v_comfort = self._encode_single(row.get('comfort_level', ''), self.comforts_vocab)
            
            # 7. Gender compatibility
            v_gender = self._encode_single(row.get('gender_compatibility', ''), self.genders_vocab)

            # Combined vector
            full_vec = np.concatenate([
                v_color,        # 0 : len(colors_vocab)
                v_cat,          # len(colors) : len(colors) + len(categories)
                v_budget,       # 3 features
                v_event_venue,  # len(events) + len(venues)
                v_style,        # len(styles)
                v_comfort,      # len(comforts)
                v_gender        # len(genders)
            ])
            feature_rows.append(full_vec)

        self.is_fitted = True
        feature_matrix = np.array(feature_rows, dtype=np.float32)

        # Track column index boundaries for component similarity scoring
        curr = 0
        self.slices = {
            'color': slice(curr, curr + len(self.colors_vocab)),
            'category': slice(curr + len(self.colors_vocab), curr + len(self.colors_vocab) + len(self.categories_vocab)),
            'budget': slice(curr + len(self.colors_vocab) + len(self.categories_vocab), 
                            curr + len(self.colors_vocab) + len(self.categories_vocab) + 3),
            'event_venue': slice(curr + len(self.colors_vocab) + len(self.categories_vocab) + 3,
                                 curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab)),
            'style': slice(curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab),
                           curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab) + len(self.styles_vocab)),
            'comfort': slice(curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab) + len(self.styles_vocab),
                             curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab) + len(self.styles_vocab) + len(self.comforts_vocab)),
            'gender': slice(curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab) + len(self.styles_vocab) + len(self.comforts_vocab),
                            curr + len(self.colors_vocab) + len(self.categories_vocab) + 3 + len(self.events_vocab) + len(self.venues_vocab) + len(self.styles_vocab) + len(self.comforts_vocab) + len(self.genders_vocab))
        }

        return feature_matrix, self.slices

    def transform_user_preferences(self, user_prefs):
        """
        Transforms a user's form submission dictionary into a standardized feature vector.
        """
        if not self.is_fitted:
            raise RuntimeError("OutfitPreprocessor must be fitted before transforming user preferences.")
        
        # Color vector: use explicit preferred_colour if chosen; otherwise use official day_colour
        pref_colour = self._clean_str(user_prefs.get('preferred_colour', ''))
        day_colour = self._clean_str(user_prefs.get('day_colour', ''))

        if pref_colour and pref_colour.lower() != 'day colour':
            v_color = self._encode_multilabel(pref_colour, self.colors_vocab, exact_only=True)
            if np.linalg.norm(v_color) == 0.0:
                v_color = self._encode_multilabel(pref_colour, self.colors_vocab)
            if np.linalg.norm(v_color) == 0.0 and day_colour:
                v_color = self._encode_multilabel(day_colour, self.colors_vocab, exact_only=True)
        else:
            v_color = self._encode_multilabel(day_colour, self.colors_vocab, exact_only=True)
            if np.linalg.norm(v_color) == 0.0 and day_colour:
                v_color = self._encode_multilabel(day_colour, self.colors_vocab)

        # Outfit category
        v_cat = self._encode_single(user_prefs.get('outfit_type', ''), self.categories_vocab)

        # Budget vector: map user min and max budget using fitted scaler
        u_min = float(user_prefs.get('min_budget', 0.0))
        u_max = float(user_prefs.get('max_budget', 5000.0))
        u_avg = (u_min + u_max) / 2.0
        budget_df = pd.DataFrame([[u_min, u_max, u_avg]], columns=['min_price', 'max_price', 'avg_price'])
        v_budget = self.scaler.transform(budget_df)[0]

        # Events & venues
        v_event = self._encode_single(user_prefs.get('event_type', ''), self.events_vocab)
        v_venue = self._encode_single(user_prefs.get('venue', ''), self.venues_vocab)
        v_event_venue = np.concatenate([v_event, v_venue])

        # Style
        v_style = self._encode_single(user_prefs.get('fashion_style', ''), self.styles_vocab)

        # Comfort
        v_comfort = self._encode_single(user_prefs.get('comfort_preference', ''), self.comforts_vocab)

        # Gender
        v_gender = self._encode_single(user_prefs.get('gender', ''), self.genders_vocab)

        user_vector = np.concatenate([
            v_color, v_cat, v_budget, v_event_venue, v_style, v_comfort, v_gender
        ])
        return user_vector.astype(np.float32)
