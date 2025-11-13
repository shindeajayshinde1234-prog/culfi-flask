# from app import app, db, Product

# with app.app_context():
#     db.drop_all()
#     db.create_all()

#     if not Product.query.first():
#         '''
#         sample_products = [
#             Product(
#                 name="Chocolate Cake",
#                 category="Cakes",
#                 price=450,
#                 image="chocolate.jpg",
#                 description="Rich chocolate flavor"
#             ),
#             Product(
#                 name="Vanilla Cake",
#                 category="Cakes",
#                 price=400,
#                 image="vanila.jpg",
#                 description="Classic vanilla delight"
#             ),
#             Product(
#                 name="Malai Kulfi",
#                 category="Kulfi",
#                 price=120,
#                 image="malaiKulfi.jpg",
#                 description="Traditional malai kulfi"
#             ),
#             Product(
#                 name="Kesar Pista Kulfi",
#                 category="Kulfi",
#                 price=150,
#                 image="Pista.jpg",
#                 description="Premium dry fruit taste"
#             ),
#             Product(
#                 name="Dry Fruit Sundae",
#                 category="Sundaes",
#                 price=180,
#                 image="dryfruit_sundae.jpg",
#                 description="Loaded with nuts & cream"
#             )
#         ]
# '''






#         db.session.add_all(sample_products)
#         db.session.commit()
#         print("✅ Database initialized with demo products (with categories)")
#     else:
#         print("✅ Tables already exist, skipping insert.")




from app import app, db, Product

with app.app_context():
    # Drop existing tables (if any)
    db.drop_all()
    # Create new tables
    db.create_all()

    # Check if products already exist
    if not Product.query.first():
        # Sample products to insert
        sample_products = [
            Product(
                name="Triple Rice",
                category="Non_Veg",
                price=120,
                image="TripleRice.jpg",
                description="TripleRice"
            ),
            Product(
                name="FriedRice",
                category="Non_Veg",
                price=120,
                image="VegFriedRice.jpg",
                description="VegFriedRice"
            ),
            Product(
                name="Gobi Manchurian",
                category="Veg",
                price=90,
                image="Manchurian.jpg",
                description="Gobi Manchurian"
            ),
            Product(
                name="img",
                category="Veg",
                price=50,
                image="img.jpg",
                description="Premium dry fruit taste"
            ),
            # Product(
            #     name="Dry Fruit Sundae",
            #     category="Veg",
            #     price=180,
            #     image="dryfruit_sundae.jpg",
            #     description="Loaded with nuts & cream"
            # )
        ]

        # Add products to database
        db.session.add_all(sample_products)
        db.session.commit()
        print("✅ Database initialized with demo products (with categories)")
    else:
        print("✅ Tables already exist, skipping insert.")
