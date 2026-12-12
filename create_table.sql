CREATE DATABASE payments_db;
USE payments_db;

CREATE TABLE transactions (
    transaction_id    VARCHAR(20) PRIMARY KEY,
    txn_datetime      DATETIME,
    customer_id       VARCHAR(20),
    merchant          VARCHAR(50),
    payment_method    VARCHAR(30),
    bank              VARCHAR(30),
    city              VARCHAR(30),
    amount            DECIMAL(10,2),
    status            VARCHAR(20),
    settlement_status VARCHAR(20)
);