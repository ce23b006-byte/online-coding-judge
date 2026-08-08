from app.db import Base, engine, SessionLocal
from app.models import Problem, TestCase

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if not db.query(Problem).first():
    p = Problem(
        title="Sum Two Numbers",
        description="Read two integers and print their sum.",
        difficulty="Easy",
        starter_code="a, b = map(int, input().split())\nprint(a + b)\n",
    )
    p.test_cases = [
        TestCase(input_data="2 3\n", expected_output="5"),
        TestCase(input_data="10 20\n", expected_output="30"),
    ]
    db.add(p)
    db.commit()
    print("Seeded sample problem.")
else:
    print("Problems already exist.")

db.close()
