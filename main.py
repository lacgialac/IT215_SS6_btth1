from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class Course(BaseModel):
    id: int = Field(gt=0)
    code: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=2, max_length=100)
    duration: int = Field(gt=0)
    fee: int = Field(gt=0)

@app.get("/courses")
def get_courses(
    keyword: Optional[str] = None,
    min_fee: Optional[int] = Query(None, ge=0),
    max_fee: Optional[int] = Query(None, ge=0)
):
    result = courses

    if keyword:
        keyword = keyword.lower()
        result = [
            c for c in result
            if keyword in c["name"].lower()
            or keyword in c["code"].lower()
        ]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return result


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    raise HTTPException(status_code=404, detail="Course not found")


@app.post("/courses", status_code=201)
def create_course(course: Course):

    for c in courses:
        if c["id"] == course.id:
            raise HTTPException(status_code=400, detail="ID already exists")

        if c["code"].lower() == course.code.lower():
            raise HTTPException(status_code=400, detail="Code already exists")

    courses.append(course.model_dump())
    return {
        "message": "Course created successfully",
        "data": course
    }


@app.put("/courses/{course_id}")
def update_course(course_id: int, updated_course: Course):

    for index, course in enumerate(courses):

        if course["id"] == course_id:

            for c in courses:
                if (
                    c["id"] != course_id
                    and c["code"].lower() == updated_course.code.lower()
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Code already exists"
                    )

            courses[index] = updated_course.model_dump()

            return {
                "message": "Course updated successfully",
                "data": updated_course
            }

    raise HTTPException(status_code=404, detail="Course not found")



@app.delete("/courses/{course_id}")
def delete_course(course_id: int):

    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted = courses.pop(index)
            return {
                "message": "Course deleted successfully",
                "data": deleted
            }

    raise HTTPException(status_code=404, detail="Course not found")