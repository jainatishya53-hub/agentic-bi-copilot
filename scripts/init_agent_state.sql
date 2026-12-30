CREATE DATABASE IF NOT EXISTS agent_state;
CREATE USER IF NOT EXISTS 'bi_agent'@'%' IDENTIFIED BY 'local_agent_password';
GRANT ALL PRIVILEGES ON agent_state.* TO 'bi_agent'@'%';
