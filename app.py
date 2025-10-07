# ---------------------------- IMPORTS ----------------------------
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_option_menu import option_menu
import io
import re

# ---------------------------- PAGE CONFIG ----------------------------
st.set_page_config(
    page_title="Netflix Dashboard Pro",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------- CSS STYLING ----------------------------
st.markdown("""
<style>
.stApp {background: linear-gradient(135deg, #0f0f0f 0%, #1a1a1a 50%, #260000 100%);
       font-family: 'Segoe UI', sans-serif; color: #fff;}
.card {background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(10px);
       padding: 25px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.08);
       margin-bottom: 25px; box-shadow: 0 10px 30px rgba(0,0,0,0.7); transition: all 0.3s ease;}
.card:hover {transform: translateY(-7px) scale(1.03); box-shadow: 0 15px 40px rgba(255,41,41,0.6);}
.stButton>button {background: linear-gradient(90deg,#e50914,#ff3333); color: white; border: none;
       padding: 16px 28px; font-weight: 700; border-radius: 14px; cursor: pointer;
       position: relative; overflow: hidden; transition: all 0.3s ease;}
.stButton>button::after {content: ""; position: absolute; width: 120%; height: 120%;
       top: -10%; left: -100%; background: rgba(255,255,255,0.15);
       transform: rotate(25deg); transition: all 0.5s ease;}
.stButton>button:hover::after {left: 100%;}
.stButton>button:hover {transform: translateY(-3px) scale(1.05); box-shadow: 0 15px 30px rgba(255,41,41,0.5);}
.stButton>button:active {transform: scale(0.98);}
.dataframe {background: rgba(0,0,0,0.4); border-radius: 14px; padding: 12px; border: 1px solid rgba(255,255,255,0.1);}
.metric {font-size: 2rem; color: #ff3333; transition: all 0.5s ease;}
.metric:hover {transform: scale(1.2); color: #e50914;}
.fade-in {animation: fadeIn 1s ease-in-out forwards;}
@keyframes fadeIn {from {opacity:0; transform:translateY(20px);} to {opacity:1; transform:translateY(0);}}
</style>
""", unsafe_allow_html=True)

# ---------------------------- LOAD DATA ----------------------------
try:
    df = pd.read_csv("Netflix Dataset.csv")
except FileNotFoundError:
    st.error("❌ 'Netflix Dataset.csv' not found! Please upload the dataset in the app folder.")
    st.stop()

df.columns = df.columns.str.strip()

# ---------------------------- STANDARDIZE COLUMNS ----------------------------
# Release Year
for col in ["Release_Date", "Release Date"]:
    if col in df.columns:
        df["Release Year"] = pd.to_datetime(df[col], errors="coerce").dt.year
        break
else:
    df["Release Year"] = None
df["Release Year"] = pd.to_numeric(df["Release Year"], errors="coerce")

# Category
if "Category" not in df.columns and "Type" in df.columns:
    df["Category"] = df["Type"]

# Genre
if "Listed_in" in df.columns:
    df["Genre"] = df["Listed_in"].fillna("Unknown")
elif "Genre" in df.columns:
    df["Genre"] = df["Genre"].fillna("Unknown")
else:
    df["Genre"] = df["Category"]

# Country
if "Country" in df.columns:
    df["Country"] = df["Country"].fillna("Unknown")
else:
    df["Country"] = "Unknown"

# Filter dataset year range
df = df[(df["Release Year"] >= 2008) & (df["Release Year"] <= 2021)]

# ---------------------------- HELPER FUNCTIONS ----------------------------
def apply_filter(df, column, selected):
    if not selected or "All" in selected:
        return df
    return df[df[column].isin(selected)]

def parse_duration(duration):
    if pd.isna(duration): return None
    try:
        duration = str(duration).strip()
        if 'min' in duration:
            return int(re.search(r'(\d+)', duration).group(1))
        elif 'h' in duration:
            h = int(re.search(r'(\d+)', duration).group(1))
            return h * 60
        elif 'Season' in duration or 'season' in duration:
            # Estimate: 1 season ~ 10 episodes * 45 min = 450 min
            seasons = int(re.search(r'(\d+)', duration).group(1))
            return seasons * 450
    except:
        return None
    return None


@st.cache_data
def get_filtered_df(df, years, genres, countries):
    df_f = df.copy()
    years = [y for y in years if y != "All"]
    genres = [g for g in genres if g != "All"]
    countries = [c for c in countries if c != "All"]
    df_f = apply_filter(df_f, 'Release Year', years)
    df_f = apply_filter(df_f, 'Genre', genres)
    df_f = apply_filter(df_f, 'Country', countries)
    return df_f

@st.cache_data
def get_top_people(df, col, top_n=10):
    if col not in df.columns:
        return pd.DataFrame()
    series = df[col].dropna().str.split(',', expand=True).stack()
    series = series.str.strip()
    return series.value_counts().head(top_n).reset_index()

# ---------------------------- SIDEBAR NAVIGATION ----------------------------
with st.sidebar:
    selected = option_menu(
        "Navigation",
        ["Home", "Overview", "Movies vs TV", "Genre Trends", 
         "Country Analysis", "Time Trend", "Rating & Duration", "Top People", "People vs Genre", "Recommendations", "Explore"],
        icons=["house", "table", "film", "bar-chart", "globe", "clock", "star", "person-lines-fill", "grid-1x2", "lightbulb", "eye"],
        menu_icon="cast",
        default_index=0
    )

# ---------------------------- FILTERS ----------------------------
st.sidebar.header("🔍 Filters")
years = sorted(df['Release Year'].dropna().unique().astype(int).tolist())
year_filter = st.sidebar.multiselect("Select Year(s)", ["All"] + years, default=["All"])
genres = sorted(df['Genre'].dropna().unique().tolist())
genre_filter = st.sidebar.multiselect("Select Genre(s)", ["All"] + genres, default=["All"])
countries = sorted(df['Country'].dropna().unique().tolist())
country_filter = st.sidebar.multiselect("Select Country(s)", ["All"] + countries, default=["All"])

df_filtered = get_filtered_df(df, year_filter, genre_filter, country_filter)

st.sidebar.download_button(
    "📥 Download Filtered CSV", 
    df_filtered.to_csv(index=False).encode("utf-8"), 
    "Netflix_Filtered.csv"
)

# ---------------------------- PAGE FUNCTIONS ----------------------------
def page_home():
    st.title("🎬 Netflix Dashboard Pro")
    st.markdown("""
        <div class="card fade-in">
            <h2 style="color:#ff3333;">Welcome to the Netflix Dataset Analysis Project</h2>
            <p>This app analyzes 7,789 records of Netflix content from 2008-2021. Explore interactive visualizations & insights:</p>
            <ul style="color:white; font-size:16px;">
                <li>🎥 Distribution of Movies vs TV Shows</li>
                <li>🎭 Popular Genres & their Trends</li>
                <li>🌍 Country-wise Content Contribution</li>
                <li>⏳ Time Trend Analysis</li>
                <li>📌 Strategic Recommendations</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Titles", len(df_filtered))
    col2.metric("Movies", len(df_filtered[df_filtered['Category']=="Movie"]))
    col3.metric("TV Shows", len(df_filtered[df_filtered['Category']=="TV Show"]))

def page_dataset_overview():
    st.title("📊 Dataset Overview")
    st.dataframe(df_filtered, use_container_width=True)
    st.write("### Missing Values")
    st.dataframe(df_filtered.isnull().sum().to_frame("Missing Values"), use_container_width=True)

def page_movies_vs_tv():
    st.title("🎥 Movies vs TV Shows")
    counts = df_filtered['Category'].value_counts().reset_index()
    counts.columns = ['Category','Count']
    fig = px.bar(counts, x='Category', y='Count', color='Category', text='Count',
                 color_discrete_sequence=px.colors.qualitative.Set2)
    st.plotly_chart(fig, use_container_width=True)

def page_genre_trends():
    st.title("🎭 Genre Trends Over Time")
    top_n = st.slider("Select Top N Genres to Display", min_value=3, max_value=15, value=10)
    df_explode = df_filtered.copy()
    df_explode = df_explode.assign(Genre=df_explode['Genre'].str.split(',')).explode('Genre')
    df_explode['Genre'] = df_explode['Genre'].str.strip()
    top_genres = df_explode['Genre'].value_counts().head(top_n).index.tolist()
    df_top = df_explode[df_explode['Genre'].isin(top_genres)]
    df_trend = df_top.groupby(['Release Year','Genre']).size().reset_index(name='Count')
    fig = px.line(df_trend, x='Release Year', y='Count', color='Genre', markers=True,
                  labels={'Count':'Number of Titles','Release Year':'Year'})
    fig.update_layout(title=f"Popularity Trends of Top {top_n} Genres (2008-2021)")
    st.plotly_chart(fig, use_container_width=True)

def page_country_analysis():
    st.title("🌍 Country Analysis")
    top_n = st.slider("Select Top N Countries to Display", min_value=3, max_value=20, value=10)
    df_explode = df_filtered.copy()
    df_explode = df_explode.assign(Country=df_explode['Country'].str.split(',')).explode('Country')
    df_explode['Country'] = df_explode['Country'].str.strip()
    country_counts = df_explode['Country'].value_counts().head(top_n).reset_index()
    country_counts.columns = ['Country','Count']
    fig = px.bar(country_counts, y='Country', x='Count', orientation='h', text='Count',
                 color='Country', color_discrete_sequence=px.colors.sequential.Reds)
    fig.update_layout(title=f"Top {top_n} Countries Contributing Content")
    st.plotly_chart(fig, use_container_width=True)

def page_time_trend():
    st.title("⏳ Content Over Time")
    df_years = df_filtered.dropna(subset=['Release Year'])
    counts_year = df_years.groupby(['Release Year','Category']).size().reset_index(name='Count')
    fig = px.line(counts_year, x='Release Year', y='Count', color='Category', markers=True)
    st.plotly_chart(fig, use_container_width=True)

def page_rating_duration():
    st.title("⭐ Rating & Duration Analysis")
    if "Rating" in df_filtered.columns:
        rating_counts = df_filtered['Rating'].value_counts().reset_index()
        rating_counts.columns=['Rating','Count']
        fig = px.pie(rating_counts, values='Count', names='Rating', hole=0.4)
        st.plotly_chart(fig, use_container_width=True)
    
    if "Duration" in df_filtered.columns:
        movies = df_filtered[df_filtered['Category']=="Movie"].copy()
        tvshows = df_filtered[df_filtered['Category']=="TV Show"].copy()
        movies['Duration_Min'] = movies['Duration'].apply(parse_duration)
        tvshows['Duration_Min'] = tvshows['Duration'].apply(parse_duration)
        fig_movies = px.histogram(movies.dropna(subset=['Duration_Min']), x='Duration_Min', nbins=30, color_discrete_sequence=['#e50914'])
        fig_movies.update_layout(title="Movie Duration Distribution (minutes)", xaxis_title="Duration (min)", yaxis_title="Count")
        fig_tv = px.histogram(tvshows.dropna(subset=['Duration_Min']), x='Duration_Min', nbins=30, color_discrete_sequence=['#ff3333'])
        fig_tv.update_layout(title="TV Show Duration Distribution (minutes)", xaxis_title="Duration (min)", yaxis_title="Count")
        st.plotly_chart(fig_movies, use_container_width=True)
        st.plotly_chart(fig_tv, use_container_width=True)

def page_top_people():
    st.title("🎬 Top Directors & Cast")
    top_n = st.slider("Select Top N People to Display", min_value=3, max_value=20, value=10)
    if "Director" in df_filtered.columns:
        top_directors = get_top_people(df_filtered, "Director", top_n)
        if not top_directors.empty:
            top_directors.columns = ['Director', 'Count']
            st.subheader(f"Top {top_n} Directors")
            fig_dir = px.bar(top_directors, y='Director', x='Count', orientation='h', text='Count',
                             color='Director', color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_dir, use_container_width=True)

    if "Cast" in df_filtered.columns:
        top_cast = get_top_people(df_filtered, "Cast", top_n)
        if not top_cast.empty:
            top_cast.columns = ['Cast', 'Count']
            st.subheader(f"Top {top_n} Cast Members")
            fig_cast = px.bar(top_cast, y='Cast', x='Count', orientation='h', text='Count',
                              color='Cast', color_discrete_sequence=px.colors.qualitative.Dark2)
            st.plotly_chart(fig_cast, use_container_width=True)

def page_people_genre_heatmap():
    st.title("🎭 Director & Cast Genre Heatmap")
    top_n_people = st.slider("Select Top N People (Directors & Cast)", min_value=3, max_value=20, value=10)

    if "Director" in df_filtered.columns:
        directors_series = df_filtered[['Director','Genre']].dropna()
        directors_series = directors_series.assign(Director=directors_series['Director'].str.split(',')).explode('Director')
        directors_series['Director'] = directors_series['Director'].str.strip()
        directors_series = directors_series.assign(Genre=directors_series['Genre'].str.split(',')).explode('Genre')
        directors_series['Genre'] = directors_series['Genre'].str.strip()
        top_directors = directors_series['Director'].value_counts().head(top_n_people).index.tolist()
        df_directors_top = directors_series[directors_series['Director'].isin(top_directors)]
        heat_director = df_directors_top.groupby(['Director','Genre']).size().reset_index(name='Count')
        fig_dir_heat = px.density_heatmap(heat_director, x='Genre', y='Director', z='Count', 
                                          color_continuous_scale='Viridis', text_auto=True)
        fig_dir_heat.update_layout(title=f"Top {top_n_people} Directors by Genre")
        st.subheader("Director vs Genre")
        st.plotly_chart(fig_dir_heat, use_container_width=True)

    if "Cast" in df_filtered.columns:
        cast_series = df_filtered[['Cast','Genre']].dropna()
        cast_series = cast_series.assign(Cast=cast_series['Cast'].str.split(',')).explode('Cast')
        cast_series['Cast'] = cast_series['Cast'].str.strip()
        cast_series = cast_series.assign(Genre=cast_series['Genre'].str.split(',')).explode('Genre')
        cast_series['Genre'] = cast_series['Genre'].str.strip()
        top_cast = cast_series['Cast'].value_counts().head(top_n_people).index.tolist()
        df_cast_top = cast_series[cast_series['Cast'].isin(top_cast)]
        heat_cast = df_cast_top.groupby(['Cast','Genre']).size().reset_index(name='Count')
        fig_cast_heat = px.density_heatmap(heat_cast, x='Genre', y='Cast', z='Count', 
                                           color_continuous_scale='Cividis', text_auto=True)
        fig_cast_heat.update_layout(title=f"Top {top_n_people} Cast Members by Genre")
        st.subheader("Cast vs Genre")
        st.plotly_chart(fig_cast_heat, use_container_width=True)

def page_recommendations():
    st.title("📌 Strategic Recommendations")
    recs = [
        ("Strengthen Netflix Originals",
         "Invest in high-quality, unique shows and movies to reduce dependency on third-party studios. Focus on franchises, award-winning content, and original storytelling to build brand loyalty."),
        ("Global Expansion & Localization",
         "Target emerging markets such as India, Africa, and Southeast Asia. Offer regional pricing, local language dubbing/subtitles, and culturally relevant content to attract wider audiences."),
        ("Diversify Content Genres",
         "Expand into underrepresented categories like Anime, Documentaries, Regional Drama, and Short Films. This captures niche audiences and increases retention across diverse segments."),
        ("Multi-Language Content",
         "Produce more series and movies in multiple languages. Include subtitles and dubbing to boost engagement, increase viewership, and enhance accessibility."),
        ("Data-Driven Recommendations",
         "Leverage AI & ML for personalized recommendations. Analyze user behavior, viewing history, and content preferences to reduce churn and increase subscription renewals."),
        ("Strategic Partnerships & Collaborations",
         "Collaborate with local studios, telecom providers, and streaming platforms. Bundled subscriptions and co-productions can expand reach and strengthen market presence."),
        ("Content Acquisition Strategy",
         "Analyze global content trends and licensing opportunities. Focus on acquiring popular international content to maintain competitive advantage over regional OTT platforms.")
    ]
    for idx, (title, desc) in enumerate(recs, start=1):
        st.markdown(f"""
        <div class="card fade-in">
            <h3 style="color:#FF3333;">{idx}. {title}</h3>
            <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)

def page_search_explore():
    st.title("🔎 Search & Explore Netflix Data")
    query = st.text_input("Search Titles (Keyword)")
    df_search = df_filtered.copy()
    if query:
        df_search = df_search[df_search['Title'].str.contains(query, case=False, na=False)]
    st.dataframe(df_search, use_container_width=True)

# ---------------------------- PAGE ROUTER ----------------------------
pages = {
    "Home": page_home,
    "Overview": page_dataset_overview,
    "Movies vs TV": page_movies_vs_tv,
    "Genre Trends": page_genre_trends,
    "Country Analysis": page_country_analysis,
    "Time Trend": page_time_trend,
    "Rating & Duration": page_rating_duration,
    "Top People": page_top_people,
    "People vs Genre": page_people_genre_heatmap,
    "Recommendations": page_recommendations,
    "Explore": page_search_explore
}

if selected in pages:
    pages[selected]()
