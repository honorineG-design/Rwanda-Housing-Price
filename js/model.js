const PRICE_MODEL = {
  encode(form) {
    const f = {};
    MODEL_DATA.features.forEach(feat => { f[feat] = 0; });
    f['bedrooms'] = parseInt(form.bedrooms) || 0;
    f['bathrooms'] = parseInt(form.bathrooms) || 0;
    f['area_sqm'] = parseFloat(form.area_sqm) || 0;
    f['floors'] = parseInt(form.floors) || 1;
    f['year_built'] = parseInt(form.year_built) || 2020;
    f['age'] = 2024 - f['year_built'];
    f['parking'] = parseInt(form.parking) || 0;
    f['solar_power'] = parseInt(form.solar) || 0;
    f['furnished'] = parseInt(form.furnished) || 0;
    f['rooms_total'] = f['bedrooms'] + f['bathrooms'];
    f[`district_${form.district}`] = 1;
    f[`prop_${form.property_type}`] = 1;
    f[`road_${form.road_access}`] = 1;
    f[`internet_${form.internet}`] = 1;
    f[`prox_${form.proximity}`] = 1;
    f['bedroom_area_ratio'] = f['area_sqm'] > 0 ? Math.round(f['bedrooms'] / f['area_sqm'] * 10000) / 10000 : 0;
    f['price_per_sqm'] = 0;
    return f;
  },

  predict(form) {
    const encoded = this.encode(form);
    const features = MODEL_DATA.features;
    const mean = MODEL_DATA.scaler_mean;
    const std = MODEL_DATA.scaler_std;
    const coef = MODEL_DATA.coef;
    const intercept = MODEL_DATA.intercept;

    const scaled = features.map((feat, i) => {
      return std[i] > 0 ? (encoded[feat] - mean[i]) / std[i] : 0;
    });

    let price = intercept;
    scaled.forEach((val, i) => { price += val * coef[i]; });
    price = Math.max(price, 20000);

    const monthlyEst = Math.round(price * 0.007) + 100;
    const downPayment = Math.round(price * 0.2);

    let factors = [];
    const contrib = features.map((feat, i) => ({ name: feat, val: scaled[i] * coef[i] }));
    contrib.sort((a, b) => Math.abs(b.val) - Math.abs(a.val));
    contrib.slice(0, 5).forEach(c => {
      const cn = c.name.replace(/^(district_|prop_|road_|internet_|prox_)/, '');
      factors.push({ name: cn, impact: c.val > 0 ? 'increases' : 'decreases', magnitude: Math.abs(c.val) });
    });

    return {
      price: Math.round(price),
      formatted: APP.formatPrice(Math.round(price)),
      monthlyEstimate: monthlyEst,
      downPayment: downPayment,
      factors: factors,
      areaPrice: Math.round(price / Math.max(encoded['area_sqm'], 1)),
      encoded: encoded
    };
  }
};
