create table raw_upi_sms (
    id int auto_increment primary key,
    sms_text TEXT not null,
    ingestion_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);