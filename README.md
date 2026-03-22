# LearnHub Online Course Platform

A FastAPI backend project for managing online courses, student enrollments, wishlist flow, search, sorting, filtering, pagination, and course CRUD operations.

## Project Overview

This project is built as an **Online Course Platform** backend using **FastAPI**.  
It covers:

- Basic GET routes
- POST routes with Pydantic validation
- Helper functions
- CRUD operations
- Wishlist multi-step workflow
- Search, sort, filter, and pagination

## Features

### Day 1 Features
- Home route
- Get all courses
- Get course by ID
- Get all enrollments
- Course summary

### Day 2 Features
- Enrollment request validation using Pydantic
- Field validation with minimum lengths and numeric constraints

### Day 3 Features
- Helper functions:
  - `find_course(course_id)`
  - `calculate_enrollment_fee(price, seats_left, coupon_code)`
  - `filter_courses_logic()`

### Day 4 Features
- Add new course
- Update course details
- Delete course with validation

### Day 5 Features
- Wishlist add
- Wishlist remove
- Wishlist enroll-all workflow

### Day 6 Features
- Course search
- Course sorting
- Course pagination
- Enrollment search
- Enrollment sorting
- Enrollment pagination
- Combined browse endpoint

## Tech Stack

- Python
- FastAPI
- Uvicorn
- Pydantic

## Installation

### 1. Clone or download the project
Place your `main.py` and `requirements.txt` in the same folder.

### 2. Install dependencies

```bash
pip install -r requirements.txt
