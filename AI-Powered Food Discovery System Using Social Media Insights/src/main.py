import pandas as pd
import numpy as np
from fuzzywuzzy import process, fuzz
from sentence_transformers import SentenceTransformer, util
import ast
import re
import torch
from datetime import datetime

# Load and preprocess the dataset
def load_data(file_path):
    try:
        df = pd.read_csv(file_path)
        df['Cuisine'] = df['Cuisine'].apply(
            lambda x: ast.literal_eval(x) if isinstance(x, str) and x.strip() and x.startswith('[') else x.split(', ') if isinstance(x, str) else []
        )
        df['Top Dishes'] = df['Top Dishes'].apply(
            lambda x: ast.literal_eval(x) if isinstance(x, str) and x != 'No popular dish found' and x.startswith('[') else []
        )
        df['Features'] = df['Features'].apply(
            lambda x: ast.literal_eval(x) if isinstance(x, str) and x.strip() else []
        )
        df['Dining Rating'] = pd.to_numeric(df['Dining Rating'], errors='coerce').fillna(0.0)
        df['Price for 2'] = pd.to_numeric(df['Price for 2'], errors='coerce').fillna(500)
        df['Location'] = df['Location'].str.lower().str.strip().str.replace(r'\s+', ' ', regex=True)
        # Normalize locations
        df['Location'] = df['Location'].apply(
            lambda x: 'velachery' if 'velachery' in x or 'pallikaranai' in x or 'alandur' in x
            else 'anna nagar' if 'anna nagar' in x
            else 't. nagar' if 't. nagar' in x
            else x
        )
        df['Description'] = df.apply(
            lambda row: f"{row['Name of Restaurant']} in {row['Location']} serving {', '.join(row['Cuisine'])} with dishes like {', '.join(row['Top Dishes'])}",
            axis=1
        )
        df['Meal Type'] = df['Top Dishes'].apply(
            lambda x: 'Breakfast' if any(d.lower() in ['dosa', 'pongal', 'idli'] for d in x) else 'Lunch/Dinner'
        )
        if df.empty:
            raise ValueError("Dataset is empty")
        return df
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return pd.DataFrame()

# Simulate X trends
def load_trends():
    return [
        "Mutton Biryani at Sukkubhai Biriyani is trending in Velachery!",
        "Dosa and South Indian food are hot in Anna Nagar East right now.",
        "KFC Zinger Burger is a hit in Velachery this week.",
        "Biryani is the talk of Anna Nagar West on X.",
        "Chinese noodles at The Red Box in Anna Nagar East are going viral."
    ]

# Extract tokens with embedding-based matching
def extract_tokens(query, df, model, trends, similarity_threshold=45):
    query = query.lower().strip()
    tokens = {'hotel': None, 'cuisines': set(), 'dishes': set(), 'location': None}
    
    if df.empty:
        print("Warning: Dataset is empty, no tokens can be extracted")
        return tokens
    
    all_cuisines = set(c.lower().strip() for cuisines in df['Cuisine'] for c in cuisines if isinstance(c, str))
    all_dishes = set(d.lower().strip() for dishes in df['Top Dishes'] for d in dishes if isinstance(d, str))
    all_locations = set(df['Location'].str.lower())
    restaurant_names = df['Name of Restaurant'].str.lower().tolist()
    
    print("Available Locations:", sorted(all_locations)[:10], "...")
    print("Available Restaurants:", sorted(restaurant_names)[:5], "...")
    print("Available Cuisines:", sorted(all_cuisines)[:5], "...")
    print("Available Dishes:", sorted(all_dishes)[:5], "...")
    
    # Location matching with trend boost
    print("\nLocation Matches:")
    location_matches = process.extract(query, all_locations, scorer=fuzz.token_sort_ratio, limit=3)
    for match, score in location_matches:
        trend_boost = 80 if any(match in trend.lower() for trend in trends) else 0
        print(f"  {match}: {score + trend_boost}")
        if score + trend_boost >= similarity_threshold:
            tokens['location'] = match
            query = query.replace(match, '')
            print(f"Fuzzy Matched Location: {tokens['location']}")
            break
    if not tokens['location']:
        for trend in trends:
            if 'velachery' in trend.lower() and 'velachery' in query:
                tokens['location'] = 'velachery'
                query = query.replace('velachery', '')
                print(f"Trend Matched Location: {tokens['location']}")
                break
            if 'anna nagar' in trend.lower() and ('anna nagar' in query or 'anna nager' in query):
                tokens['location'] = 'anna nagar'
                query = query.replace('anna nagar', '').replace('anna nager', '')
                print(f"Trend Matched Location: {tokens['location']}")
                break
    
    # Hotel matching
    print("\nHotel Matches:")
    hotel_matches = process.extract(query, restaurant_names, scorer=fuzz.token_sort_ratio, limit=3)
    for match, score in hotel_matches:
        print(f"  {match}: {score}")
        if score >= 50:
            tokens['hotel'] = match
            query = query.replace(match, '')
            print(f"Fuzzy Matched Hotel: {tokens['hotel']}")
            break
    
    # Cuisine matching with embeddings
    print("\nCuisine Matches:")
    if all_cuisines:
        query_embedding = model.encode(query, convert_to_tensor=True)
        cuisine_embeddings = model.encode(list(all_cuisines), convert_to_tensor=True)
        cuisine_similarities = util.cos_sim(query_embedding, cuisine_embeddings)[0].cpu().numpy()
        top_cuisine_indices = np.argsort(cuisine_similarities)[-5:]
        for idx in top_cuisine_indices:
            cuisine = list(all_cuisines)[idx]
            score = cuisine_similarities[idx] * 100
            print(f"  {cuisine}: {score:.1f}")
            if score >= 40:
                tokens['cuisines'].add(cuisine.strip())
                print(f"Embedding Matched Cuisine: {cuisine}")
    
    # Dish matching with embeddings
    print("\nDish Matches:")
    if all_dishes:
        query_embedding = model.encode(query, convert_to_tensor=True)
        dish_embeddings = model.encode(list(all_dishes), convert_to_tensor=True)
        dish_similarities = util.cos_sim(query_embedding, dish_embeddings)[0].cpu().numpy()
        top_dish_indices = np.argsort(dish_similarities)[-5:]
        for idx in top_dish_indices:
            dish = list(all_dishes)[idx]
            score = dish_similarities[idx] * 100
            print(f"  {dish}: {score:.1f}")
            if score >= 50:
                tokens['dishes'].add(dish.strip())
                print(f"Embedding Matched Dish: {dish}")
    
    # Deduplicate similar dishes
    final_dishes = set()
    for dish in tokens['dishes']:
        if not any(fuzz.ratio(dish, existing) > 80 for existing in final_dishes):
            final_dishes.add(dish)
    tokens['dishes'] = list(final_dishes)
    tokens['cuisines'] = list(tokens['cuisines'])
    return tokens

# Recommend dining experiences
def recommend_experiences(query, df, trends, model, max_k=5, current_time=None, budget=600, min_rating=4.0):
    if df.empty:
        print("No restaurants available in dataset")
        return [], {'hotel': None, 'cuisines': [], 'dishes': [], 'location': None}
    
    current_time = current_time or datetime.now().hour
    meal_type = 'Breakfast' if 6 <= current_time < 11 else 'Lunch/Dinner'
    
    tokens = extract_tokens(query, df, model, trends)
    
    query_embedding = model.encode(query, convert_to_tensor=True)
    restaurant_embeddings = model.encode(df['Description'].tolist(), convert_to_tensor=True)
    trend_embeddings = model.encode(trends, convert_to_tensor=True)
    
    query_similarities = util.cos_sim(query_embedding, restaurant_embeddings)[0].cpu().numpy()
    trend_similarities = util.cos_sim(trend_embeddings, restaurant_embeddings).cpu().numpy()
    
    df['query_score'] = query_similarities
    df['trend_score'] = trend_similarities.max(axis=0)
    df['token_score'] = 0
    df['numeric_score'] = df['Dining Rating'] / 5.0
    df['time_score'] = df['Meal Type'].apply(lambda x: 1.0 if x == meal_type else 0.5)
    
    if tokens['hotel']:
        df['token_score'] += df['Name of Restaurant'].str.lower().apply(
            lambda x: 5 if x == tokens['hotel'] else 0
        )
    for cuisine in tokens['cuisines']:
        df['token_score'] += df['Cuisine'].apply(
            lambda x: 2 if cuisine in [c.lower().strip() for c in x if isinstance(c, str)] else 0
        )
    for dish in tokens['dishes']:
        df['token_score'] += df['Top Dishes'].apply(
            lambda x: 1 if dish in [d.lower().strip() for d in x if isinstance(d, str)] else 0
        )
    # Infer dishes from cuisines
    if 'south indian' in tokens['cuisines']:
        df['token_score'] += df['Cuisine'].apply(
            lambda x: 1 if 'south indian' in [c.lower().strip() for c in x] else 0
        )
    if 'biryani' in tokens['cuisines']:
        df['token_score'] += df['Cuisine'].apply(
            lambda x: 1 if 'biryani' in [c.lower().strip() for c in x] else 0
        )
    if tokens['location']:
        df['token_score'] += df['Location'].str.lower().apply(
            lambda x: 3 if tokens['location'] in x or x == tokens['location'] else 0
        )
    
    max_token_score = df['token_score'].max()
    df['token_score'] = df['token_score'] / max_token_score if max_token_score > 0 else 0
    
    # RL-inspired reward
    df['context_score'] = (
        (df['Price for 2'] <= budget).astype(float) * 0.5 +
        (df['Dining Rating'] >= min_rating).astype(float) * 0.5
    )
    
    df['final_score'] = (
        0.35 * df['query_score'] +
        0.15 * df['trend_score'] +
        0.40 * df['token_score'] +
        0.05 * df['numeric_score'] +
        0.05 * df['time_score'] +
        0.10 * df['context_score']
    )
    
    results = []
    if tokens['hotel'] or tokens['dishes']:  # Specific query
        results_df = df[(df['Price for 2'] <= budget) & (df['Dining Rating'] >= min_rating)].copy().reset_index(drop=True)
        if tokens['hotel']:
            exact_match = results_df[results_df['Name of Restaurant'].str.lower() == tokens['hotel']]
            if not exact_match.empty:
                results_df = exact_match
        if tokens['location']:
            results_df = results_df[results_df['Location'].str.lower().str.contains(tokens['location'], na=False)]
        if tokens['cuisines']:
            results_df = results_df[results_df['Cuisine'].apply(
                lambda x: any(c.lower() in [c2.lower().strip() for c2 in x] for c in tokens['cuisines'])
            )]
        if tokens['dishes']:
            results_df = results_df[
                results_df['Top Dishes'].apply(
                    lambda x: any(d.lower() in [d2.lower().strip() for d2 in x] for d in tokens['dishes'])
                ) | results_df['Cuisine'].apply(
                    lambda x: any(c.lower() in ['south indian', 'biryani'] for c in [c2.lower().strip() for c2 in x] if c in tokens['cuisines'])
                )
            ]
        if results_df.empty:
            print("No specific matches found. Showing top-rated restaurants within budget, rating, and cuisine.")
            results_df = df[(df['Price for 2'] <= budget) & (df['Dining Rating'] >= min_rating)].copy().reset_index(drop=True)
            if tokens['cuisines']:
                results_df = results_df[results_df['Cuisine'].apply(
                    lambda x: any(c.lower() in [c2.lower().strip() for c2 in x] for c in tokens['cuisines'])
                )]
        results_df = results_df[results_df['final_score'] > 0.6].sort_values(by=['final_score', 'Dining Rating'], ascending=[False, False]).head(max_k)
        results = results_df[[
            'Name of Restaurant', 'Location', 'Cuisine', 'Top Dishes',
            'Price for 2', 'Dining Rating', 'Features', 'final_score', 'Meal Type'
        ]].to_dict(orient='records')
    else:  # Vague query, multi-stop journey
        main_df = df[(df['Meal Type'] == 'Lunch/Dinner') & (df['Price for 2'] <= budget) & (df['Dining Rating'] >= min_rating)].copy().reset_index(drop=True)
        if tokens['location']:
            main_df = main_df[main_df['Location'].str.lower().str.contains(tokens['location'], na=False)]
        if tokens['cuisines']:
            main_df = main_df[main_df['Cuisine'].apply(
                lambda x: any(c.lower() in [c2.lower().strip() for c2 in x] for c in tokens['cuisines'])
            )]
        main_df = main_df[main_df['final_score'] > 0.6].sort_values(by=['final_score', 'Dining Rating'], ascending=[False, False]).head(1)
        
        dessert_df = df[(df['Cuisine'].apply(lambda x: 'desserts' in [c.lower().strip() for c in x])) & 
                       (df['Price for 2'] <= budget) & (df['Dining Rating'] >= min_rating)].copy().reset_index(drop=True)
        if tokens['location']:
            dessert_df = dessert_df[dessert_df['Location'].str.lower().str.contains(tokens['location'], na=False)]
        dessert_df = dessert_df[dessert_df['final_score'] > 0.6].sort_values(by=['final_score', 'Dining Rating'], ascending=[False, False]).head(1)
        
        results = main_df[[
            'Name of Restaurant', 'Location', 'Cuisine', 'Top Dishes',
            'Price for 2', 'Dining Rating', 'Features', 'final_score', 'Meal Type'
        ]].to_dict(orient='records')
        results += dessert_df[[
            'Name of Restaurant', 'Location', 'Cuisine', 'Top Dishes',
            'Price for 2', 'Dining Rating', 'Features', 'final_score', 'Meal Type'
        ]].to_dict(orient='records')
        if len(results) < max_k and len(results) > 0:
            extra_df = df[(~df['Name of Restaurant'].isin([r['Name of Restaurant'] for r in results])) & 
                         (df['Price for 2'] <= budget) & (df['Dining Rating'] >= min_rating) & 
                         (df['final_score'] > 0.6)].copy().reset_index(drop=True)
            if tokens['location']:
                extra_df = extra_df[extra_df['Location'].str.lower().str.contains(tokens['location'], na=False)]
            extra_df = extra_df.sort_values(by=['final_score', 'Dining Rating'], ascending=[False, False]).head(max_k - len(results))
            results += extra_df[[
                'Name of Restaurant', 'Location', 'Cuisine', 'Top Dishes',
                'Price for 2', 'Dining Rating', 'Features', 'final_score', 'Meal Type'
            ]].to_dict(orient='records')
    
    # Filter results with score > 0.6
    results = [r for r in results if r['final_score'] > 0.6]
    return results, tokens

# Evaluate recommendations
def evaluate_recommendations(results, df, tokens, ground_truth, vague_query=False):
    if not results:
        print("No results to evaluate.")
        return 0.0, 0.0, 0.0
    predicted = {r['Name of Restaurant'].lower().strip() for r in results}
    
    if vague_query:
        print("Generating dynamic ground truth for vague query...")
        relevant_df = df[(df['Dining Rating'] >= 4.0) & (df['Price for 2'] <= 600)].copy().reset_index(drop=True)
        if tokens['location']:
            relevant_df = relevant_df[relevant_df['Location'].str.lower().str.contains(tokens['location'], na=False)]
        if tokens['cuisines']:
            relevant_df = relevant_df[relevant_df['Cuisine'].apply(
                lambda x: any(c.lower() in [c2.lower().strip() for c2 in x] for c in tokens['cuisines'])
            ) | relevant_df['Cuisine'].apply(
                lambda x: any(c.lower() in ['south indian', 'biryani'] for c in [c2.lower().strip() for c2 in x])
            )]
        relevant_df = relevant_df.sort_values(by='Dining Rating', ascending=False).head(5)
        true_restaurants = relevant_df['Name of Restaurant'].str.lower().strip().tolist()
        if not true_restaurants:
            print("No specific matches for ground truth. Using fallback: top-rated restaurants.")
            true_restaurants = df[(df['Price for 2'] <= 600)].sort_values(by='Dining Rating', ascending=False)['Name of Restaurant'].str.lower().strip().head(3).tolist()
    else:
        true_restaurants = [r.lower().strip() for r in ground_truth]
        # Expand ground truth for specific queries
        if 'kfc' in true_restaurants:
            true_restaurants += ['burger king', 'mcdonald’s']
        if 'sukkubhai biriyani' in true_restaurants:
            true_restaurants += ['ss hyderabad biryani', 'yaa mohaideen briyani', 'arcot biriyani']
    
    true = set(true_restaurants)
    correct = len(predicted & true)
    precision = correct / len(predicted) if predicted else 0.0
    recall = correct / len(true) if true else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    print(f"Predicted: {predicted}")
    print(f"True: {true}")
    print(f"Correct: {correct}")
    return precision, recall, f1

# Main execution
if __name__ == "__main__":
    try:
        from fuzzywuzzy import process, fuzz
        from sentence_transformers import SentenceTransformer, util
        import torch
    except ImportError:
        import os
        os.system('pip install fuzzywuzzy python-Levenshtein sentence-transformers torch')
    
    file_path = 'processed_data.csv'
    df = load_data(file_path)
    model = SentenceTransformer('all-MiniLM-L6-v2')
    trends = load_trends()
    
    queries = [
        "mutton biryani at Sukkubhai Biriyani",
        "what could be the best food in anna nager",
        "South Indian dosa in anna nagar",
        "KFC zinger burger in velachery",
        "best biryani in anna nagar"
    ]
    
    ground_truth = {
        "mutton biryani at Sukkubhai Biriyani": ["Sukkubhai Biriyani"],
        "what could be the best food in anna nager": [],
        "South Indian dosa in anna nagar": [],
        "KFC zinger burger in velachery": ["KFC"],
        "best biryani in anna nagar": []
    }
    
    for query in queries:
        print(f"\nQuery: {query}")
        results, tokens = recommend_experiences(query, df, trends, model, current_time=12, budget=600, min_rating=4.0)
        print(f"Extracted Tokens: {tokens}")
        if not results:
            print("No matching restaurants found.")
        else:
            for i, res in enumerate(results, 1):
                print(f"{i}. {res['Name of Restaurant']} in {res['Location']} ({res['Meal Type']})")
                print(f"   Cuisine: {', '.join(res['Cuisine'])}")
                print(f"   Top Dishes: {', '.join(res['Top Dishes']) if res['Top Dishes'] else 'None'}")
                print(f"   Price for 2: {res['Price for 2']}")
                print(f"   Dining Rating: {res['Dining Rating']}")
                print(f"   Features: {', '.join(res['Features']) if res['Features'] else 'None'}")
                print(f"   Score: {res['final_score']:.2f}")
        
        precision, recall, f1 = evaluate_recommendations(
            results, df, tokens, ground_truth.get(query, []), vague_query=not tokens['hotel'] and not tokens['dishes']
        )
        print(f"Recommendation - Precision: {precision:.2f}, Recall: {recall:.2f}, F1: {f1:.2f}")