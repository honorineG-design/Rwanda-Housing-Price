import json, random, csv, os, math
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

random.seed(42)
np.random.seed(42)

districts = ['Gasabo', 'Nyarugenge', 'Kicukiro', 'Rubavu', 'Musanze', 'Huye', 'Muhanga', 'Nyamagabe', 'Rusizi', 'Nyagatare']
property_types = ['Apartment', 'House', 'Villa']
road_access = ['Paved', 'Gravel', 'Unpaved']
internet_types = ['Fiber', 'DSL', 'None']
proximity = ['City Center', 'Suburb', 'Rural']

district_base = {
    'Gasabo': 250000, 'Nyarugenge': 280000, 'Kicukiro': 230000,
    'Rubavu': 180000, 'Musanze': 160000, 'Huye': 150000,
    'Muhanga': 130000, 'Nyamagabe': 90000, 'Rusizi': 110000, 'Nyagatare': 100000
}

def generate_housing_data(n=2000):
    data = []
    for _ in range(n):
        district = random.choice(districts)
        prop_type = random.choice(property_types)
        bedrooms = random.randint(1, 6)
        bathrooms = min(bedrooms + random.randint(0, 2), 5)
        area = random.randint(30, 500) if prop_type == 'Apartment' else random.randint(60, 800) if prop_type == 'House' else random.randint(150, 1200)
        road = random.choice(road_access)
        parking = random.choice([0, 1])
        solar = random.choice([0, 1])
        internet = random.choice(internet_types)
        prox = random.choice(proximity)
        floors = 1 if prop_type == 'Villa' else random.randint(1, 3)
        year = random.randint(1990, 2024)
        furnished = random.choice([0, 1])

        base = district_base[district]

        if prop_type == 'Villa': base *= 1.8
        elif prop_type == 'House': base *= 1.2

        base += bedrooms * 25000 + bathrooms * 15000 + area * 500 + area * bedrooms * 80
        if road == 'Paved': base *= 1.15
        elif road == 'Gravel': base *= 1.0
        else: base *= 0.88
        if parking: base *= 1.12
        if solar: base *= 1.18
        if internet == 'Fiber': base *= 1.08
        elif internet == 'DSL': base *= 1.03

        if prox == 'City Center': base *= 1.25
        elif prox == 'Suburb': base *= 1.0
        else: base *= 0.8

        if year > 2015: base *= 1.1
        elif year < 2000: base *= 0.85
        if furnished: base *= 1.1

        if floors > 1: base *= 1.05
        noise = np.random.normal(1, 0.08)
        price = int(base * noise)
        price = max(price, 20000)

        data.append({
            'district': district, 'property_type': prop_type, 'bedrooms': bedrooms,
            'bathrooms': bathrooms, 'area_sqm': area, 'road_access': road,
            'parking': parking, 'solar_power': solar, 'internet': internet,
            'proximity': prox, 'floors': floors, 'year_built': year,
            'furnished': furnished, 'price': price
        })

    return data

def encode_features(row):
    f = {}
    f['bedrooms'] = row['bedrooms']
    f['bathrooms'] = row['bathrooms']
    f['area_sqm'] = row['area_sqm']
    f['floors'] = row['floors']
    f['year_built'] = row['year_built']
    f['age'] = 2024 - row['year_built']
    f['parking'] = row['parking']
    f['solar_power'] = row['solar_power']
    f['furnished'] = row['furnished']
    f['rooms_total'] = row['bedrooms'] + row['bathrooms']

    for d in districts: f[f'district_{d}'] = 1 if row['district'] == d else 0
    for p in property_types: f[f'prop_{p}'] = 1 if row['property_type'] == p else 0
    for r in road_access: f[f'road_{r}'] = 1 if row['road_access'] == r else 0
    for i in internet_types: f[f'internet_{i}'] = 1 if row['internet'] == i else 0
    for p in proximity: f[f'prox_{p}'] = 1 if row['proximity'] == p else 0

    f['bedroom_area_ratio'] = round(row['bedrooms'] / max(row['area_sqm'], 1), 4)
    f['price_per_sqm'] = 0
    return f

def feature_names():
    n = ['bedrooms','bathrooms','area_sqm','floors','year_built','age','parking','solar_power','furnished','rooms_total']
    for d in districts: n.append(f'district_{d}')
    for p in property_types: n.append(f'prop_{p}')
    for r in road_access: n.append(f'road_{r}')
    for i in internet_types: n.append(f'internet_{i}')
    for p in proximity: n.append(f'prox_{p}')
    n.append('bedroom_area_ratio')
    n.append('price_per_sqm')
    return n

def train_and_export():
    data = generate_housing_data(2000)
    os.makedirs('data', exist_ok=True)
    with open('data/housing_dataset.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)

    features = feature_names()
    X = []
    y = []
    for row in data:
        enc = encode_features(row)
        X.append([enc[f] for f in features])
        y.append(row['price'])

    X = np.array(X)
    y = np.array(y)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    lr = LinearRegression()
    lr.fit(X_train_scaled, y_train)

    rf = RandomForestRegressor(n_estimators=150, max_depth=20, random_state=42, n_jobs=-1)
    rf.fit(X_train_scaled, y_train)

    for name, model, Xs in [('Linear Regression', lr, X_test_scaled), ('Random Forest', rf, X_test_scaled)]:
        yp = model.predict(Xs)
        mae = mean_absolute_error(y_test, yp)
        rmse = np.sqrt(mean_squared_error(y_test, yp))
        r2 = r2_score(y_test, yp)
        print(f"{name}: MAE=${mae:,.0f}, RMSE=${rmse:,.0f}, R2={r2:.4f}")

    export = {
        'features': features,
        'coef': lr.coef_.tolist(),
        'intercept': float(lr.intercept_),
        'scaler_mean': scaler.mean_.tolist(),
        'scaler_std': scaler.scale_.tolist()
    }

    with open('js/model_data.js', 'w', encoding='utf-8') as f:
        f.write('const MODEL_DATA = ')
        json.dump(export, f)
        f.write(';\n')

    print(f"\nExported {len(features)} features to js/model_data.js")
    print(f"R2 Score: {r2_score(y_test, rf.predict(X_test_scaled)):.4f}")
    print(f"Sample prices: ${np.mean(y):,.0f} +/- ${np.std(y):,.0f}")

if __name__ == '__main__':
    train_and_export()
