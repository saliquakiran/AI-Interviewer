# backend/tests/api/models/test_base.py
import unittest
from api.models.base import BaseModel
from api.extensions import db
from sqlalchemy import Column, Integer, String
import re


# Example Model for Testing BaseModel
class TestModel(BaseModel):
    __tablename__ = "test_models"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)


class TestBaseModel(unittest.TestCase):
    def setUp(self):
        """
        Set up the test database and application context.
        """
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

    def tearDown(self):
        """
        Tear down the database and application context.
        """
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_tablename_snake_case(self):
        """
        Test that table names are correctly generated in snake_case and pluralized.
        """
        class TestClass(BaseModel):
            __tablename__ = None

        snake_case_name = re.sub(r'(?<!^)(?=[A-Z])', '_', TestClass.__name__).lower()
        self.assertEqual(TestClass.__tablename__, f"{snake_case_name}s")
        self.assertEqual(TestClass.__tablename__, "test_classes")

    def test_custom_tablename(self):
        """
        Test that custom table names are respected if explicitly defined.
        """
        self.assertEqual(TestModel.__tablename__, "test_models")

    def test_inheritance_of_tablename(self):
        """
        Test that classes inheriting BaseModel without __tablename__ use snake_case by default.
        """
        class AnotherTestModel(BaseModel):
            __tablename__ = None

        self.assertEqual(AnotherTestModel.__tablename__, "another_test_models")

    def test_table_creation(self):
        """
        Test that a model inheriting BaseModel is created correctly in the database.
        """
        test_instance = TestModel(name="Sample Name")
        db.session.add(test_instance)
        db.session.commit()

        saved_instance = TestModel.query.first()
        self.assertIsNotNone(saved_instance)
        self.assertEqual(saved_instance.name, "Sample Name")

    def test_abstract_model(self):
        """
        Test that BaseModel itself is abstract and cannot be instantiated.
        """
        with self.assertRaises(TypeError):
            instance = BaseModel()

    def test_pluralization_of_tablename(self):
        """
        Test that singular names are correctly pluralized.
        """
        class SingularModel(BaseModel):
            __tablename__ = None

        self.assertEqual(SingularModel.__tablename__, "singular_models")

    def test_tablename_with_uppercase(self):
        """
        Test that camel-case names are converted to snake_case and pluralized.
        """
        class CamelCaseModel(BaseModel):
            __tablename__ = None

        self.assertEqual(CamelCaseModel.__tablename__, "camel_case_models")

    def test_tablename_with_numbers(self):
        """
        Test that class names with numbers are handled correctly in table name generation.
        """
        class Model123(BaseModel):
            __tablename__ = None

        self.assertEqual(Model123.__tablename__, "model123s")

    def test_tablename_with_special_characters(self):
        """
        Test that special characters in class names are removed for table names.
        """
        class SpecialCharModel(BaseModel):
            __tablename__ = None

        self.assertEqual(SpecialCharModel.__tablename__, "special_char_models")

    def test_querying_inherited_model(self):
        """
        Test querying a model that inherits from BaseModel.
        """
        test_instance = TestModel(name="Query Test")
        db.session.add(test_instance)
        db.session.commit()

        saved_instance = TestModel.query.filter_by(name="Query Test").first()
        self.assertIsNotNone(saved_instance)
        self.assertEqual(saved_instance.name, "Query Test")


if __name__ == "__main__":
    unittest.main()
