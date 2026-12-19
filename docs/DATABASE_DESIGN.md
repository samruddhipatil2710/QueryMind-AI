
# QueryMind AI - Database Design

## Database
PostgreSQL

## Database Name
querymind_db

## Tables

1. customers
2. products
3. orders
4. order_items
5. payments

## Relationships

- One customer can have multiple orders.
- One order can have multiple order items.
- One product can appear in multiple order items.
- One order can have multiple payments.

## Synthetic Dataset

| Table | Records |
|---|---:|
| customers | 100 |
| products | 30 |
| orders | 300 |
| order_items | 600 |
| payments | 300 |

## Data Characteristics

- Fictional customer information.
- Multiple Indian cities.
- Different product categories.
- Orders across multiple dates.
- Multiple order and payment statuses.
- Foreign key relationships.
- Numeric constraints and indexes.

## Data Privacy

All records are synthetically generated.
No real customer or payment information is used.
