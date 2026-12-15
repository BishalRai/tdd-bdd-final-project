# Copyright 2016, 2023 John J. Rofrano. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Test cases for Product Model

Test cases can be run with:
    nosetests
    coverage report -m

While debugging just these tests it's convenient to use this:
    nosetests --stop tests/test_models.py:TestProductModel

"""
import os
import logging
import unittest
from decimal import Decimal
from service.models import Product, Category, DataValidationError, db
from service import app
from tests.factories import ProductFactory

DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)


######################################################################
#  P R O D U C T   M O D E L   T E S T   C A S E S
######################################################################
# pylint: disable=too-many-public-methods
class TestProductModel(unittest.TestCase):
    """Test Cases for Product Model"""

    @classmethod
    def setUpClass(cls):
        """This runs once before the entire test suite"""
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        Product.init_db(app)

    @classmethod
    def tearDownClass(cls):
        """This runs once after the entire test suite"""
        db.session.close()

    def setUp(self):
        """This runs before each test"""
        db.session.query(Product).delete()  # clean up the last tests
        db.session.commit()

    def tearDown(self):
        """This runs after each test"""
        db.session.remove()

    ######################################################################
    #  T E S T   C A S E S
    ######################################################################

    def test_create_a_product(self):
        """It should Create a product and assert that it exists"""
        product = Product(name="Fedora", description="A red hat", price=12.50, available=True, category=Category.CLOTHS)
        self.assertEqual(str(product), "<Product Fedora id=[None]>")
        self.assertTrue(product is not None)
        self.assertEqual(product.id, None)
        self.assertEqual(product.name, "Fedora")
        self.assertEqual(product.description, "A red hat")
        self.assertEqual(product.available, True)
        self.assertEqual(product.price, 12.50)
        self.assertEqual(product.category, Category.CLOTHS)

    def test_add_a_product(self):
        """It should Create a product and add it to the database"""
        products = Product.all()
        self.assertEqual(products, [])
        product = ProductFactory()
        product.id = None
        product.create()
        # Assert that it was assigned an id and shows up in the database
        self.assertIsNotNone(product.id)
        products = Product.all()
        self.assertEqual(len(products), 1)
        # Check that it matches the original product
        new_product = products[0]
        self.assertEqual(new_product.name, product.name)
        self.assertEqual(new_product.description, product.description)
        self.assertEqual(Decimal(new_product.price), product.price)
        self.assertEqual(new_product.available, product.available)
        self.assertEqual(new_product.category, product.category)

    #
    # ADD YOUR TEST CASES HERE
    #

    def test_read_a_product(self):
        """It should Read a product"""
        product = ProductFactory()
        logging.debug("Product: %s", product)
        product.id = None
        product.create()
        self.assertIsNotNone(product.id)

        # Fetch the product from the database
        found_product = Product.find(product.id)
        self.assertIsNotNone(found_product)

        # Verify the product properties
        self.assertEqual(found_product.id, product.id)
        self.assertEqual(found_product.name, product.name)
        self.assertEqual(found_product.description, product.description)
        self.assertEqual(Decimal(found_product.price), product.price)
        self.assertEqual(found_product.available, product.available)
        self.assertEqual(found_product.category, product.category)

    def test_update_a_product(self):
        """It should Update a product"""
        product = ProductFactory()
        logging.debug("Product: %s", product)
        product.id = None
        product.create()
        logging.debug("Created Product: %s", product)

        # Save the original ID
        product_id = product.id
        self.assertIsNotNone(product_id)

        # Update the product description
        product.description = "Updated product description"
        product.update()

        # Verify the updated product
        self.assertEqual(product.id, product_id)
        self.assertEqual(product.description, "Updated product description")

        # Fetch all products from the database
        products = Product.all()
        self.assertEqual(len(products), 1)

        # Verify the saved product
        self.assertEqual(products[0].id, product_id)
        self.assertEqual(products[0].description, "Updated product description")

    def test_delete_a_product(self):
        """It should Delete a product"""
        product = ProductFactory()
        product.id = None
        product.create()

        # Verify that the product exists
        self.assertEqual(len(Product.all()), 1)
        product_id = product.id

        # Delete the product
        product.delete()

        # Verify that the product has been deleted
        self.assertEqual(len(Product.all()), 0)
        self.assertIsNone(Product.find(product_id))

    def test_list_all_products(self):
        """It should List all products"""
        products = Product.all()
        self.assertEqual(len(products), 0)

        # Create five products
        for _ in range(5):
            product = ProductFactory()
            product.create()

        # Fetch all products from the database
        products = Product.all()
        self.assertEqual(len(products), 5)

    def test_find_by_name(self):
        """It should Find a product by name"""
        products = ProductFactory.create_batch(5)

        # Save all products to the database
        for product in products:
            product.create()

        # Get the name of the first product
        name = products[0].name

        # Count products with the same name
        count = len([product for product in products if product.name == name])

        # Find products by name
        found_products = Product.find_by_name(name)

        # Verify the number of matching products
        self.assertEqual(found_products.count(), count)

        # Verify that every product has the expected name
        for product in found_products:
            self.assertEqual(product.name, name)

    def test_find_by_availability(self):
        """It should Find a product by availability"""
        products = ProductFactory.create_batch(10)

        # Save all products to the database
        for product in products:
            product.create()

        # Get the availability of the first product
        available = products[0].available

        # Count products with the same availability
        count = len(
            [product for product in products if product.available == available]
        )

        # Find products by availability
        found_products = Product.find_by_availability(available)

        # Verify the number of matching products
        self.assertEqual(found_products.count(), count)

        # Verify the availability of each matching product
        for product in found_products:
            self.assertEqual(product.available, available)

    def test_find_by_category(self):
        """It should Find a product by category"""
        products = ProductFactory.create_batch(10)

        # Save all products to the database
        for product in products:
            product.create()

        # Get the category of the first product
        category = products[0].category

        # Count products with the same category
        count = len(
            [product for product in products if product.category == category]
        )

        # Find products by category
        found_products = Product.find_by_category(category)

        # Verify the number of matching products
        self.assertEqual(found_products.count(), count)

        # Verify the category of each matching product
        for product in found_products:
            self.assertEqual(product.category, category)

    def test_update_without_id(self):
        """It should not Update a product without an ID"""
        product = ProductFactory()
        product.id = None
        with self.assertRaises(DataValidationError):
            product.update()

    def test_deserialize_invalid_availability(self):
        """It should not Deserialize an invalid availability"""
        product = ProductFactory()
        data = product.serialize()
        data["available"] = "invalid"
        with self.assertRaises(DataValidationError):
            Product().deserialize(data)

    def test_deserialize_invalid_category(self):
        """It should not Deserialize an invalid category"""
        product = ProductFactory()
        data = product.serialize()
        data["category"] = "INVALID"
        with self.assertRaises(DataValidationError):
            Product().deserialize(data)

    def test_deserialize_invalid_data(self):
        """It should not Deserialize invalid data"""
        with self.assertRaises(DataValidationError):
            Product().deserialize(None)

    def test_find_by_price(self):
        """It should Find products by price"""
        product = ProductFactory(price=Decimal("25.50"))
        product.create()

        products = Product.find_by_price(Decimal("25.50"))
        self.assertEqual(products.count(), 1)

        products = Product.find_by_price("25.50")
        self.assertEqual(products.count(), 1)

        for found_product in products:
            self.assertEqual(found_product.price, Decimal("25.50"))
