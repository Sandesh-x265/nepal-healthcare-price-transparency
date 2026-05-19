-- Cheapest hospital per service
SELECT s.service_name,
       h.name AS hospital_name,
       p.price_npr
FROM fact_service_prices p
JOIN dim_service s ON p.service_id = s.service_id
JOIN dim_hospital h ON p.hospital_id = h.hospital_id
WHERE (s.service_name, p.price_npr) IN (
    SELECT s2.service_name, MIN(p2.price_npr)
    FROM fact_service_prices p2
    JOIN dim_service s2 ON p2.service_id = s2.service_id
    GROUP BY s2.service_name
)
ORDER BY s.service_name;

-- Average price per category
SELECT s.category,
       ROUND(AVG(p.price_npr), 2) AS avg_price_npr
FROM fact_service_prices p
JOIN dim_service s ON p.service_id = s.service_id
GROUP BY s.category
ORDER BY avg_price_npr;

-- Hospital-wise price comparison
SELECT h.name AS hospital_name,
       s.service_name,
       p.price_npr
FROM fact_service_prices p
JOIN dim_hospital h ON p.hospital_id = h.hospital_id
JOIN dim_service s ON p.service_id = s.service_id
ORDER BY h.name, s.service_name;

-- Most expensive services in Nepal
SELECT s.service_name,
       s.category,
       MAX(p.price_npr) AS max_price_npr
FROM fact_service_prices p
JOIN dim_service s ON p.service_id = s.service_id
GROUP BY s.service_name, s.category
ORDER BY max_price_npr DESC
LIMIT 10;
