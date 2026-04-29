import requests
import json

# Login to get token
login_data = {'username': 'admin', 'password': 'admin123'}
login_response = requests.post('http://localhost:5000/api/login', json=login_data)
print('Login response:', login_response.status_code)
if login_response.status_code == 200:
    token = login_response.json()['access_token']
    print('Got token')

    # Try to add a product
    product_data = {
        'name': 'Test Product',
        'barcode': '123456789',
        'category': 'Test',
        'brand': 'Test Brand'
    }
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    add_response = requests.post('http://localhost:5000/api/admin/products', json=product_data, headers=headers)
    print('Add product response:', add_response.status_code)
    print('Response:', add_response.text)
else:
    print('Login failed:', login_response.text)