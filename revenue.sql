SELECT
    i.account,
    SUM(i.amount_cents) AS billed_cents,
    SUM(p.paid_cents) AS collected_cents
FROM invoices AS i
LEFT JOIN (
    SELECT invoice_id, SUM(amount_cents) AS paid_cents
    FROM payments
    GROUP BY invoice_id
) AS p ON p.invoice_id = i.id
GROUP BY i.account
ORDER BY billed_cents DESC;
