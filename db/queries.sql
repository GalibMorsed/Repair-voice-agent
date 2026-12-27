-- Tomorrow's schedule by technician
SELECT t.name AS technician, s.slot, c.name AS customer, s.status, s.reason
FROM final_schedule s
JOIN technicians t USING (technician_id)
LEFT JOIN visits v ON v.visit_id = s.visit_id
LEFT JOIN waiting_list w ON w.waitlist_id = s.waitlist_id
JOIN customers c ON c.customer_id = COALESCE(v.customer_id, w.customer_id)
WHERE s.visit_date = CURRENT_DATE + 1
ORDER BY t.name, s.slot;
