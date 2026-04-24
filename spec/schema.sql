-- =============================================
-- Afya Database Schema
-- MySQL — run this manually to set up the DB
-- =============================================

CREATE DATABASE IF NOT EXISTS afya;
USE afya;

-- Desativar verificações temporariamente
SET FOREIGN_KEY_CHECKS = 0;

-- Remover tabelas se existirem
DROP TABLE IF EXISTS survey_choices;
DROP TABLE IF EXISTS survey_faculty_interests;
DROP TABLE IF EXISTS surveys;
DROP TABLE IF EXISTS choices;
DROP TABLE IF EXISTS faculty_interests;
DROP TABLE IF EXISTS moments;
DROP TABLE IF EXISTS users;

-- Reativar verificações
SET FOREIGN_KEY_CHECKS = 1;

-- Tabela de usuários
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    cpf VARCHAR(14) NOT NULL,
    birth_date DATE NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(255) NOT NULL,
    privacy_policy BOOLEAN NOT NULL DEFAULT FALSE,
    afya_research BOOLEAN NOT NULL DEFAULT FALSE,
    crm VARCHAR(50),
    is_doctor BOOLEAN NOT NULL DEFAULT FALSE,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de momentos
CREATE TABLE moments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    description VARCHAR(50) NOT NULL
);

INSERT INTO moments (description) VALUES
('Student'),
('Generalist'),
('Specialist'),
('Other');

-- Tabela de interesses acadêmicos
CREATE TABLE faculty_interests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    description VARCHAR(100) NOT NULL
);

INSERT INTO faculty_interests (description) VALUES
('Docente (em graduação, pós-graduação ou educação continuada)'),
('Conteudista (produzir conteúdo médico para portais e blogs)'),
('Preceptor'),
('Não tenho interesse');

-- Tabela de escolhas
CREATE TABLE choices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    description VARCHAR(50) NOT NULL
);

INSERT INTO choices (description) VALUES
('AfyaMedicalEducation'),
('AfyaWhitebook'),
('AfyaMedcel'),
('AfyaCardioPapers'),
('AfyaIclinic'),
('AfyaCollege');

-- Tabela de pesquisas (surveys)
CREATE TABLE surveys (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    moment_id INT NOT NULL,
    knows_afya BOOLEAN NOT NULL DEFAULT FALSE,
    uses_afya_products BOOLEAN NOT NULL DEFAULT FALSE,
    stars INT CHECK (stars BETWEEN 1 AND 5),
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_survey_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_survey_moment FOREIGN KEY (moment_id) REFERENCES moments(id) ON DELETE CASCADE
);

-- Relação N:N entre pesquisas e escolhas
CREATE TABLE survey_choices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    survey_id INT NOT NULL,
    choice_id INT NOT NULL,
    CONSTRAINT fk_survey_choice FOREIGN KEY (survey_id) REFERENCES surveys(id) ON DELETE CASCADE,
    CONSTRAINT fk_choice FOREIGN KEY (choice_id) REFERENCES choices(id) ON DELETE CASCADE
);

-- Relação N:N entre pesquisas e interesses acadêmicos
CREATE TABLE survey_faculty_interests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    survey_id INT NOT NULL,
    faculty_interest_id INT NOT NULL,
    CONSTRAINT fk_sf_survey FOREIGN KEY (survey_id) REFERENCES surveys(id) ON DELETE CASCADE,
    CONSTRAINT fk_sf_interest FOREIGN KEY (faculty_interest_id) REFERENCES faculty_interests(id) ON DELETE CASCADE
);

-- =============================================
-- Migration: Índices de performance
-- Afya Database
-- =============================================
 
-- surveys: JOINs com users e moments
CREATE INDEX idx_surveys_user_id   ON surveys(user_id);
CREATE INDEX idx_surveys_moment_id ON surveys(moment_id);
 
-- survey_choices: LEFT JOIN com surveys
CREATE INDEX idx_survey_choices_survey_id ON survey_choices(survey_id);
 
-- survey_faculty_interests: LEFT JOIN com surveys
CREATE INDEX idx_survey_faculty_interests_survey_id ON survey_faculty_interests(survey_id);
 