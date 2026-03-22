from fastapi import FastAPI, Query, Response, HTTPException

from pydantic import BaseModel, Field
from typing import Optional
import math

app = FastAPI(title="LearnHub Online Courses")

# ---------------------------
# Data
# ---------------------------

courses = [
    {
        "id": 1,
        "title": "Python for Web Development",
        "instructor": "Ravi Kumar",
        "category": "Web Dev",
        "level": "Beginner",
        "price": 2999,
        "seats_left": 8
    },
    {
        "id": 2,
        "title": "React Masterclass",
        "instructor": "Sneha Reddy",
        "category": "Web Dev",
        "level": "Intermediate",
        "price": 3999,
        "seats_left": 4
    },
    {
        "id": 3,
        "title": "Data Science with Python",
        "instructor": "Anil Verma",
        "category": "Data Science",
        "level": "Beginner",
        "price": 0,
        "seats_left": 12
    },
    {
        "id": 4,
        "title": "UI UX Design Basics",
        "instructor": "Priya Sharma",
        "category": "Design",
        "level": "Beginner",
        "price": 1999,
        "seats_left": 6
    },
    {
        "id": 5,
        "title": "DevOps Foundations",
        "instructor": "Kiran Rao",
        "category": "DevOps",
        "level": "Intermediate",
        "price": 4499,
        "seats_left": 3
    },
    {
        "id": 6,
        "title": "Advanced Machine Learning",
        "instructor": "Meena Joshi",
        "category": "Data Science",
        "level": "Advanced",
        "price": 5999,
        "seats_left": 2
    }
]

enrollments = []
enrollment_counter = 1

wishlist = []

# ---------------------------
# Pydantic Models
# ---------------------------

class EnrollRequest(BaseModel):
    student_name: str = Field(..., min_length=2)
    course_id: int = Field(..., gt=0)
    email: str = Field(..., min_length=5)
    payment_method: str = "card"
    coupon_code: str = ""
    gift_enrollment: bool = False
    recipient_name: str = ""

class NewCourse(BaseModel):
    title: str = Field(..., min_length=2)
    instructor: str = Field(..., min_length=2)
    category: str = Field(..., min_length=2)
    level: str = Field(..., min_length=2)
    price: int = Field(..., ge=0)
    seats_left: int = Field(..., gt=0)

class WishlistEnrollRequest(BaseModel):
    student_name: str = Field(..., min_length=2)
    payment_method: str = "card"

# ---------------------------
# Helper Functions
# ---------------------------

def find_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    return None

def calculate_enrollment_fee(price: int, seats_left: int, coupon_code: str):
    original_price = price
    early_bird_discount = 0
    coupon_discount = 0
    coupon_code = coupon_code.strip().upper()

    # Early-bird first
    if seats_left > 5:
        early_bird_discount = int(price * 0.10)
        price = price - early_bird_discount

    # Coupon after early-bird
    if coupon_code == "STUDENT20":
        coupon_discount = int(price * 0.20)
        price = price - coupon_discount
    elif coupon_code == "FLAT500":
        coupon_discount = 500
        price = price - coupon_discount

    if price < 0:
        price = 0

    return {
        "original_price": original_price,
        "early_bird_discount": early_bird_discount,
        "coupon_discount": coupon_discount,
        "final_fee": price
    }

def filter_courses_logic(
    course_list,
    category: Optional[str] = None,
    level: Optional[str] = None,
    max_price: Optional[int] = None,
    has_seats: Optional[bool] = None
):
    filtered = course_list

    if category is not None:
        filtered = [
            course for course in filtered
            if course["category"].lower() == category.lower()
        ]

    if level is not None:
        filtered = [
            course for course in filtered
            if course["level"].lower() == level.lower()
        ]

    if max_price is not None:
        filtered = [
            course for course in filtered
            if course["price"] <= max_price
        ]

    if has_seats is not None:
        if has_seats:
            filtered = [
                course for course in filtered
                if course["seats_left"] > 0
            ]
        else:
            filtered = [
                course for course in filtered
                if course["seats_left"] <= 0
            ]

    return filtered

def paginate_items(items, page: int, limit: int):
    total = len(items)
    total_pages = math.ceil(total / limit) if total > 0 else 0
    start = (page - 1) * limit
    paginated = items[start:start + limit]

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "items": paginated
    }

def create_enrollment_record(
    student_name: str,
    payment_method: str,
    course: dict,
    coupon_code: str = "",
    email: str = "wishlist@learnhub.com",
    gift_enrollment: bool = False,
    recipient_name: str = ""
):
    global enrollment_counter

    fee_data = calculate_enrollment_fee(
        price=course["price"],
        seats_left=course["seats_left"],
        coupon_code=coupon_code
    )

    enrollment = {
        "enrollment_id": enrollment_counter,
        "student_name": student_name,
        "email": email,
        "payment_method": payment_method,
        "course_id": course["id"],
        "course_title": course["title"],
        "instructor": course["instructor"],
        "original_price": fee_data["original_price"],
        "early_bird_discount": fee_data["early_bird_discount"],
        "coupon_discount": fee_data["coupon_discount"],
        "final_fee": fee_data["final_fee"],
        "gift_enrollment": gift_enrollment,
        "recipient_name": recipient_name if gift_enrollment else ""
    }

    enrollments.append(enrollment)
    enrollment_counter += 1
    course["seats_left"] -= 1

    return enrollment

# ---------------------------
# Day 1 - Basic GET Endpoints
# ---------------------------

@app.get("/")
def home():
    return {"message": "Welcome to LearnHub Online Courses"}

@app.get("/courses")
def get_courses():
    total_seats_available = sum(course["seats_left"] for course in courses)
    return {
        "courses": courses,
        "total": len(courses),
        "total_seats_available": total_seats_available
    }

@app.get("/enrollments")
def get_enrollments():
    return {
        "enrollments": enrollments,
        "total": len(enrollments)
    }

@app.get("/courses/summary")
def courses_summary():
    category_counts = {}
    for course in courses:
        category = course["category"]
        category_counts[category] = category_counts.get(category, 0) + 1

    most_expensive_course = None
    if courses:
        most_expensive_course = max(courses, key=lambda x: x["price"])

    return {
        "total_courses": len(courses),
        "free_courses_count": len([course for course in courses if course["price"] == 0]),
        "most_expensive_course": most_expensive_course,
        "total_seats_across_all_courses": sum(course["seats_left"] for course in courses),
        "count_by_category": category_counts
    }

# ---------------------------
# Day 3 + Day 6 fixed routes
# Place above /courses/{course_id}
# ---------------------------

@app.get("/courses/filter")
def filter_courses(
    category: Optional[str] = None,
    level: Optional[str] = None,
    max_price: Optional[int] = None,
    has_seats: Optional[bool] = None
):
    filtered = filter_courses_logic(courses, category, level, max_price, has_seats)
    return {
        "courses": filtered,
        "count": len(filtered)
    }

@app.get("/courses/search")
def search_courses(keyword: str):
    keyword = keyword.lower()
    results = [
        course for course in courses
        if keyword in course["title"].lower()
        or keyword in course["instructor"].lower()
        or keyword in course["category"].lower()
    ]
    return {
        "keyword": keyword,
        "courses": results,
        "total_found": len(results)
    }

@app.get("/courses/sort")
def sort_courses(
    sort_by: str = "price",
    order: str = "asc"
):
    allowed_sort = ["price", "title", "seats_left"]
    allowed_order = ["asc", "desc"]

    if sort_by not in allowed_sort:
        return {"error": "Invalid sort_by. Use price, title, or seats_left"}

    if order not in allowed_order:
        return {"error": "Invalid order. Use asc or desc"}

    reverse_sort = order == "desc"
    sorted_courses = sorted(courses, key=lambda x: x[sort_by], reverse=reverse_sort)

    return {
        "sort_by": sort_by,
        "order": order,
        "courses": sorted_courses
    }

@app.get("/courses/page")
def page_courses(
    page: int = Query(1, ge=1),
    limit: int = Query(3, ge=1, le=10)
):
    return paginate_items(courses, page, limit)

@app.get("/courses/browse")
def browse_courses(
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    level: Optional[str] = None,
    max_price: Optional[int] = None,
    sort_by: str = "price",
    order: str = "asc",
    page: int = Query(1, ge=1),
    limit: int = Query(3, ge=1, le=10)
):
    allowed_sort = ["price", "title", "seats_left"]
    allowed_order = ["asc", "desc"]

    if sort_by not in allowed_sort:
        return {"error": "Invalid sort_by. Use price, title, or seats_left"}

    if order not in allowed_order:
        return {"error": "Invalid order. Use asc or desc"}

    filtered = courses

    if keyword is not None:
        keyword_lower = keyword.lower()
        filtered = [
            course for course in filtered
            if keyword_lower in course["title"].lower()
            or keyword_lower in course["instructor"].lower()
            or keyword_lower in course["category"].lower()
        ]

    filtered = filter_courses_logic(filtered, category, level, max_price, None)

    reverse_sort = order == "desc"
    sorted_filtered = sorted(filtered, key=lambda x: x[sort_by], reverse=reverse_sort)

    pagination = paginate_items(sorted_filtered, page, limit)

    return {
        "keyword": keyword,
        "category": category,
        "level": level,
        "max_price": max_price,
        "sort_by": sort_by,
        "order": order,
        "page": pagination["page"],
        "limit": pagination["limit"],
        "total": pagination["total"],
        "total_pages": pagination["total_pages"],
        "results": pagination["items"]
    }

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = find_course(course_id)
    if course:
        return course
    return {"error": "Course not found"}

# ---------------------------
# Day 2 + Day 3 POST Enrollment
# ---------------------------

@app.post("/enrollments")
def create_enrollment(request: EnrollRequest):
    if request.gift_enrollment and request.recipient_name.strip() == "":
        return {"error": "recipient_name is required when gift_enrollment is True"}

    course = find_course(request.course_id)
    if not course:
        return {"error": "Course not found"}

    if course["seats_left"] <= 0:
        return {"error": "No seats left for this course"}

    enrollment = create_enrollment_record(
        student_name=request.student_name,
        payment_method=request.payment_method,
        course=course,
        coupon_code=request.coupon_code,
        email=request.email,
        gift_enrollment=request.gift_enrollment,
        recipient_name=request.recipient_name
    )

    return enrollment

# ---------------------------
# Day 4 CRUD for Courses
# ---------------------------

@app.post("/courses")
def add_course(new_course: NewCourse, response: Response):
    for course in courses:
        if course["title"].lower() == new_course.title.lower():
            return {"error": "Course title already exists"}

    new_id = max(course["id"] for course in courses) + 1 if courses else 1

    course_data = {
        "id": new_id,
        "title": new_course.title,
        "instructor": new_course.instructor,
        "category": new_course.category,
        "level": new_course.level,
        "price": new_course.price,
        "seats_left": new_course.seats_left
    }

    courses.append(course_data)
    response.status_code = 201
    return course_data

@app.put("/courses/{course_id}")
def update_course(
    course_id: int,
    price: Optional[int] = None,
    seats_left: Optional[int] = None
):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if price is not None:
        course["price"] = price

    if seats_left is not None:
        course["seats_left"] = seats_left

    return course

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    for enrollment in enrollments:
        if enrollment["course_id"] == course_id:
            return {"error": "Cannot delete course with enrolled students"}

    courses.remove(course)
    return {
        "message": "Course deleted successfully",
        "deleted_course": course["title"]
    }

# ---------------------------
# Day 5 Wishlist Workflow
# ---------------------------

@app.post("/wishlist/add")
def add_to_wishlist(student_name: str, course_id: int):
    course = find_course(course_id)
    if not course:
        return {"error": "Course not found"}

    for item in wishlist:
        if item["student_name"].lower() == student_name.lower() and item["course_id"] == course_id:
            return {"error": "This course is already in the wishlist for this student"}

    wishlist_item = {
        "student_name": student_name,
        "course_id": course["id"],
        "course_title": course["title"],
        "price": course["price"]
    }

    wishlist.append(wishlist_item)
    return {
        "message": "Course added to wishlist",
        "item": wishlist_item
    }

@app.get("/wishlist")
def get_wishlist():
    total_value = sum(item["price"] for item in wishlist)
    return {
        "wishlist": wishlist,
        "total_wishlist_value": total_value
    }

@app.delete("/wishlist/remove/{course_id}")
def remove_from_wishlist(course_id: int, student_name: str):
    for item in wishlist:
        if item["course_id"] == course_id and item["student_name"].lower() == student_name.lower():
            wishlist.remove(item)
            return {"message": "Wishlist item removed successfully"}

    return {"error": "Wishlist item not found"}

@app.post("/wishlist/enroll-all")
def enroll_all_from_wishlist(request: WishlistEnrollRequest, response: Response):
    student_items = [
        item for item in wishlist
        if item["student_name"].lower() == request.student_name.lower()
    ]

    if not student_items:
        return {"error": "No wishlist items found for this student"}

    confirmations = []
    grand_total_fee = 0
    items_to_remove = []

    for item in student_items:
        course = find_course(item["course_id"])
        if not course:
            continue

        if course["seats_left"] <= 0:
            confirmations.append({
                "course_id": course["id"],
                "course_title": course["title"],
                "status": "failed",
                "reason": "No seats left"
            })
            continue

        enrollment = create_enrollment_record(
            student_name=request.student_name,
            payment_method=request.payment_method,
            course=course,
            coupon_code="",
            email="wishlist@learnhub.com"
        )
        confirmations.append({
            "course_id": course["id"],
            "course_title": course["title"],
            "status": "enrolled",
            "enrollment": enrollment
        })
        grand_total_fee += enrollment["final_fee"]
        items_to_remove.append(item)

    for item in items_to_remove:
        if item in wishlist:
            wishlist.remove(item)

    response.status_code = 201
    return {
        "student_name": request.student_name,
        "total_enrolled": len([c for c in confirmations if c["status"] == "enrolled"]),
        "grand_total_fee": grand_total_fee,
        "confirmations": confirmations
    }

# ---------------------------
# Day 6 Enrollment Search / Sort / Pagination
# Place fixed routes before any variable route
# ---------------------------

@app.get("/enrollments/search")
def search_enrollments(student_name: str):
    results = [
        enrollment for enrollment in enrollments
        if student_name.lower() in enrollment["student_name"].lower()
    ]
    return {
        "student_name": student_name,
        "enrollments": results,
        "total_found": len(results)
    }

@app.get("/enrollments/sort")
def sort_enrollments(order: str = "asc"):
    if order not in ["asc", "desc"]:
        return {"error": "Invalid order. Use asc or desc"}

    reverse_sort = order == "desc"
    sorted_list = sorted(enrollments, key=lambda x: x["final_fee"], reverse=reverse_sort)

    return {
        "order": order,
        "enrollments": sorted_list
    }

@app.get("/enrollments/page")
def page_enrollments(
    page: int = Query(1, ge=1),
    limit: int = Query(3, ge=1, le=10)
):
    return paginate_items(enrollments, page, limit)