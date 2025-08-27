import requests
import os
import pandas as pd
from wordcloud import WordCloud
import streamlit as st
from chatlib import openai

def get_movies_by_name(movie_name, adult='false', language='en-US', page=1):
    '''Fetch movie reviews from The Movie Database (TMDB) API by name'''
    url = "https://api.themoviedb.org/3/search/movie?query="
    token = os.environ.get("TMDB_API_TOKEN")
    headers = {
        "accept": "application/json",
        "Authorization": "Bearer " + token
    }
    url = f"{url}{movie_name}&include_adult={adult}&language={language}&page={page}"

    response = requests.get(url, headers=headers).json()
    if 'results' in response:
        df = pd.DataFrame(response['results'])[['original_title', 'original_language', 'release_date', 'id']]
        return df
    return pd.DataFrame()


#print(create_movie_dataframe("Inception"))

def get_reviews_by_movie_name(movie_name, adult = 'false', language='en-US', page=1):
    '''Fetch reviews for a specific movie by its ID from TMDB API'''
    movie_df = get_movies_by_name(movie_name, adult, language='en-US', page=1)
    movie_id = movie_df[movie_df['original_title'].str.lower() == movie_name.lower()]['id'].values[0]
    url = f"https://api.themoviedb.org/3/movie/{movie_id}/reviews?language={language}&page={page}"
    token = os.environ.get("TMDB_API_TOKEN")
    headers = {
        "accept": "application/json",
        "Authorization": "Bearer " + token
    }

    response = requests.get(url, headers=headers)
    json_response = response.json()
    if 'results' in json_response:
        df = pd.DataFrame(json_response['results'])[['author', 'content', 'created_at', 'id']]
        return df    
    return pd.DataFrame()

# New UI: Streamlit app to fetch reviews and plot a word cloud

def analyse_sentiment_with_gpt(review_text):
    o = openai(verbose = False)
    o.setModel("gpt-4.1-nano", verbose = False)
    o.Optset('temperature', 1.0)
    x = o.Responses("You are a sentiment analysis model. Classify the sentiment of the following review as Positive, Negative, or Neutral. Respond only with one word:\n\n" + review_text, printResponse=False)
    return x.output_text.strip()

def plot_wordcloud_for_result(df):
    '''Generate a WordCloud from reviews fetched for the given movie name'''
    text = df['content'].str.cat(sep=' ')
    if not text:
        return None
    wc = WordCloud(width=800, height=400, background_color='white').generate(text)
    return wc


def run_streamlit_app():                                                                                                                                                    
    st.title("TMDB Movie Reviews WordCloud")                                                                                                                                
    movie_name = st.text_input("Movie name", value="Inception", key="movie_name_input")                                                                                     
    if st.button("Generate Word Cloud"):                                                                                                                                    
        tmdb_result = get_reviews_by_movie_name(movie_name)                                                                                                                        
        wc = plot_wordcloud_for_result(tmdb_result)                                                                                                                          
        if wc:                                                                                                                                                              
            st.image(wc.to_image(), caption=f"Word Cloud for {movie_name}", use_column_width=True)                                                                          
        else:                                                                                                                                                               
            st.write("No reviews found or failed to fetch reviews.")
        # Proceed with sentiment analysis if reviews are available                                                                                                          
        if tmdb_result is not None and not tmdb_result.empty:                                                                                                               
            sentiments = {'positive': 0, 'negative': 0, 'neutral': 0}
            i = 0                                                                                                       
            for content in tmdb_result['content']:                                                                                                                          
                sentiment = analyse_sentiment_with_gpt(content)                                                                                                             
                if sentiment.lower() in sentiments:                                                                                                                         
                    sentiments[sentiment.lower()] += 1                                                                                                                      
                else:                                                                                                                                                       
                    # Handle unexpected sentiment labels if necessary                                                                                                       
                    pass
                i += 1
            
            total = sum(sentiments.values())
            if total != i:
                st.warning("Warning: Mismatch in sentiment count and total reviews processed.")
            if total > 0:                                                                                                                                                   
                pos_pct = (sentiments['positive'] / total) * 100                                                                                                            
                neg_pct = (sentiments['negative'] / total) * 100                                                                                                            
                neu_pct = (sentiments['neutral'] / total) * 100                                                                                                             
            else:                                                                                                                                                           
                pos_pct = neg_pct = neu_pct = 0                                                                                                                             

            # Display sentiment percentages                                                                                                                                 
            with st.expander("Sentiment Analysis Breakdown"):                                                                                                               
                st.write(f"Positive: {pos_pct:.2f}%")                                                                                                                       
                st.write(f"Negative: {neg_pct:.2f}%")                                                                                                                       
                st.write(f"Neutral: {neu_pct:.2f}%")                                                                                                                        
        else:                                                                                                                                                               
            st.write("No review data available for sentiment analysis.")                                                                                                    
    with st.expander("Word Cloud Panel"):                                                                                                                                   
        st.write("Enter a movie name above to generate and display its word cloud.")  


if __name__ == "__main__":
    run_streamlit_app()