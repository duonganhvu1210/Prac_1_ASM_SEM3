<<<<<<< HEAD
# Prac_1_ASM_SEM3
Code for practice 1
=======
﻿# Flask + MongoDB Atlas (Sample Data)

## Run
1) Tạo venv & cài:
   \py -m venv venv\
   \.\venv\Scripts\activate\
   \pip install Flask pymongo python-dotenv dnspython\

2) Tạo .env:
   \MONGODB_URI=...\
   \MONGODB_DB=sample_mflix\
   \MONGODB_COLLECTION=movies\

3) Chạy:
   \python app.py\ → http://127.0.0.1:5000

## APIs
- GET  /api/movies?q=&limit=&skip=
- GET  /api/movies/:id
- POST /api/movies
- PATCH/PUT /api/movies/:id
- DELETE /api/movies/:id
- GET  /api/agg/top-genres?top=10
- GET  /api/agg/avg-rating-by-year?from=2000&to=2025
- GET  /api/agg/top-rated?min_votes=1000&limit=10
>>>>>>> 22fda3e (Initial commit: Flask + MongoDB Atlas sample (CRUD + Aggregations))
