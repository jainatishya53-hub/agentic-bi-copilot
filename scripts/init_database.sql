CREATE USER IF NOT EXISTS 'bi_reader'@'%' IDENTIFIED BY 'local_reader_password';
GRANT SELECT ON bi_copilot.* TO 'bi_reader'@'%';
