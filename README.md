# DevStyle Shop — Python Full Stack (Django)

**Educational demo project for Vivek Kumar, BCA Semester III, NBCA-308P.**

This is a newly developed Django version of DevStyle Shop, separate from the prior React/TypeScript project. It reuses the three product photographs from the existing `vivekrajput5465-maker/devstyle-shop` repository. It does not represent the original implementation completed during industrial training.

## Run on Windows

1. Extract the ZIP to a folder. Open that folder in VS Code or File Explorer.
2. If Django is not installed, open a terminal in the folder and run `python -m pip install -r requirements.txt`.
3. Double-click `START.bat` or use these commands:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Visit http://127.0.0.1:8000/ in your browser. Leave the terminal open. Press Ctrl+C in the terminal to stop the server.

## Admin panel

In another terminal in the same folder, run `python manage.py createsuperuser`. Choose your own username and password. Then visit http://127.0.0.1:8000/admin/ and log in. Products and order status are editable. No preset admin credentials are included.

## Demo steps

1. Browse and search the catalogue.
2. Open a product and add it to the cart; update its quantity.
3. Register or log in. Continue to checkout with fictional details.
4. Place a demo Cash on Delivery order. View order history.
5. Open the admin panel and inspect the saved order and remaining product stock.

## How code connects

- `manage.py`: Runs Django commands.
- `devstyle/settings.py`: Django configuration and SQLite database connection.
- `devstyle/urls.py` and `shop/urls.py`: Define URL routes.
- `shop/models.py`: Product, order, order item database models, connected to Django's built-in User model.
- `shop/views.py`: Browsing, registration, cart, checkout, and order logic (Python).
- `shop/forms.py`: Validates checkout input.
- `shop/templates/shop/`: HTML templates for all pages.
- `shop/static/shop/style.css`: Responsive CSS.
- `shop/static/shop/images/`: Original project product photographs.
- `shop/admin.py`: Product and order dashboard.
- `shop/migrations/`: Creates database tables.
- `shop/tests.py`: Automated functional tests.

## Data flow

Browser -> URL -> Django view -> Model/SQLite -> HTML template -> Browser

The cart uses a Django session. The order is saved in SQLite only when checkout succeeds. Django authentication hashes passwords; CSRF tokens protect POST forms. Checkout recalculates totals from server-side prices and decreases stock in a transaction.

## Viva questions

1. **What is Django?** A Python web framework used to create web applications.
2. **What is MVT?** Model stores data, View handles requests, Template renders HTML.
3. **Which database is used?** SQLite. It stores structured tables in a local file.
4. **What does `models.py` do?** It defines data tables using Python classes.
5. **What is a URL route?** It connects a request path to a view function.
6. **How does login work?** Django's authentication checks hashed passwords and starts a user session.
7. **Where is the cart stored?** In the Django session, with product IDs and quantities.
8. **How are orders stored?** An Order row contains customer and total; OrderItem rows contain items, prices and quantities.
9. **What is a foreign key?** A relationship between a row and another table, such as Order and User.
10. **Why use `transaction.atomic()`?** It rolls back stock/order changes if checkout fails.
11. **What is CSRF protection?** It verifies legitimate form submissions to help prevent cross-site request forgery.
12. **What can an admin do?** Add or update products, view customer orders and update order status.
13. **Why is checkout a demo?** No real payment, delivery, tax computation or fulfillment service is connected.
14. **What language handles backend logic?** Python; HTML and CSS render the user interface.
15. **What is a migration?** A recorded database schema change Django applies with `migrate`.

## Tests

Run `python manage.py test`. The tests use a temporary database. Development configuration is local-only; do not publish it unchanged. For a new database, run migrations and seed again. The demo has no live payment gateway, email delivery, shipping or automatic restocking on cancellation.
