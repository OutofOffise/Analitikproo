# Freelance Analytics Dashboard

Интерактивный дашборд с 3D-фоном, тёмной темой и анимациями.

## Деплой

1. Залей на GitHub
2. Зайди на [share.streamlit.io](https://share.streamlit.io)
3. New app → выбери репозиторий
4. Main file path: `app.py`
5. Deploy

## Структура

```
├── .streamlit/
│   └── config.toml
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── orders.csv
```

## Фичи

- 3D wireframe-треугольники на фоне (Three.js), реагируют на мышь и скролл
- Тёмная тема с красными акцентами
- Тёмная таблица данных
- Минималистичный дизайн без эмодзи
- 4 интерактивных графика Plotly
- Экспорт CSV
