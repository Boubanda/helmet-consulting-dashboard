-- ===================================
-- HELMET CONSULTING - Base de données
-- Projet Dashboard Metabase
-- ===================================

-- Création de la base de données
DROP DATABASE IF EXISTS helmet_consulting;
CREATE DATABASE helmet_consulting CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE helmet_consulting;

-- ===================================
-- TABLE 1 : CONSULTANTS
-- ===================================
CREATE TABLE consultants (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(50) NOT NULL,
    prenom VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    poste VARCHAR(100) NOT NULL,
    date_embauche DATE NOT NULL,
    tarif_jour DECIMAL(10,2) NOT NULL,
    statut ENUM('actif', 'inactif', 'conge') DEFAULT 'actif',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ===================================
-- TABLE 2 : CLIENTS
-- ===================================
CREATE TABLE clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_entreprise VARCHAR(100) NOT NULL,
    secteur VARCHAR(50) NOT NULL,
    taille ENUM('startup', 'PME', 'ETI', 'grand_compte') NOT NULL,
    date_signature DATE NOT NULL,
    contact_principal VARCHAR(100) NOT NULL,
    email_contact VARCHAR(100) NOT NULL,
    telephone VARCHAR(20),
    adresse TEXT,
    ville VARCHAR(50),
    pays VARCHAR(50) DEFAULT 'France',
    statut ENUM('actif', 'prospect', 'ancien') DEFAULT 'actif',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ===================================
-- TABLE 3 : PROJETS
-- ===================================
CREATE TABLE projets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_projet VARCHAR(150) NOT NULL,
    client_id INT NOT NULL,
    description TEXT,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    budget DECIMAL(12,2) NOT NULL,
    statut ENUM('en_cours', 'termine', 'suspendu', 'annule') DEFAULT 'en_cours',
    type_projet ENUM('conseil', 'audit', 'developpement', 'formation', 'support') NOT NULL,
    priorite ENUM('basse', 'moyenne', 'haute', 'critique') DEFAULT 'moyenne',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ===================================
-- TABLE 4 : AFFECTATIONS
-- ===================================
CREATE TABLE affectations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    consultant_id INT NOT NULL,
    projet_id INT NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE,
    taux_occupation DECIMAL(5,2) NOT NULL COMMENT 'Pourcentage de temps alloué (0-100)',
    role_mission VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (consultant_id) REFERENCES consultants(id) ON DELETE CASCADE,
    FOREIGN KEY (projet_id) REFERENCES projets(id) ON DELETE CASCADE,
    CHECK (taux_occupation >= 0 AND taux_occupation <= 100)
) ENGINE=InnoDB;

-- ===================================
-- TABLE 5 : FACTURES
-- ===================================
CREATE TABLE factures (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero_facture VARCHAR(50) UNIQUE NOT NULL,
    projet_id INT NOT NULL,
    montant_ht DECIMAL(12,2) NOT NULL,
    tva DECIMAL(12,2) NOT NULL,
    montant_ttc DECIMAL(12,2) NOT NULL,
    date_emission DATE NOT NULL,
    date_echeance DATE NOT NULL,
    date_paiement DATE,
    statut ENUM('brouillon', 'envoyee', 'payee', 'en_retard', 'annulee') DEFAULT 'brouillon',
    mode_paiement ENUM('virement', 'cheque', 'cb', 'autre'),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (projet_id) REFERENCES projets(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ===================================
-- TABLE 6 : TICKETS SUPPORT
-- ===================================
CREATE TABLE tickets_support (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero_ticket VARCHAR(50) UNIQUE NOT NULL,
    client_id INT NOT NULL,
    projet_id INT,
    sujet VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    statut ENUM('nouveau', 'en_cours', 'resolu', 'ferme') DEFAULT 'nouveau',
    priorite ENUM('basse', 'moyenne', 'haute', 'urgente') DEFAULT 'moyenne',
    categorie ENUM('technique', 'facturation', 'demande', 'incident', 'autre') NOT NULL,
    date_creation DATETIME DEFAULT CURRENT_TIMESTAMP,
    date_resolution DATETIME,
    temps_resolution_heures INT,
    note_satisfaction TINYINT COMMENT 'Note de 1 à 5',
    commentaire_satisfaction TEXT,
    assigne_a INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE,
    FOREIGN KEY (projet_id) REFERENCES projets(id) ON DELETE SET NULL,
    FOREIGN KEY (assigne_a) REFERENCES consultants(id) ON DELETE SET NULL,
    CHECK (note_satisfaction >= 1 AND note_satisfaction <= 5)
) ENGINE=InnoDB;

-- ===================================
-- INDEX POUR OPTIMISER LES REQUÊTES
-- ===================================
CREATE INDEX idx_projets_client ON projets(client_id);
CREATE INDEX idx_projets_statut ON projets(statut);
CREATE INDEX idx_projets_dates ON projets(date_debut, date_fin);

CREATE INDEX idx_affectations_consultant ON affectations(consultant_id);
CREATE INDEX idx_affectations_projet ON affectations(projet_id);

CREATE INDEX idx_factures_projet ON factures(projet_id);
CREATE INDEX idx_factures_statut ON factures(statut);
CREATE INDEX idx_factures_dates ON factures(date_emission, date_paiement);

CREATE INDEX idx_tickets_client ON tickets_support(client_id);
CREATE INDEX idx_tickets_projet ON tickets_support(projet_id);
CREATE INDEX idx_tickets_statut ON tickets_support(statut);
CREATE INDEX idx_tickets_date ON tickets_support(date_creation);

-- ===================================
-- VUES POUR LES DASHBOARDS
-- ===================================

-- Vue 1 : Occupation des consultants
CREATE VIEW v_occupation_consultants AS
SELECT 
    c.id,
    CONCAT(c.prenom, ' ', c.nom) AS consultant,
    c.poste,
    c.statut,
    c.tarif_jour,
    COUNT(DISTINCT a.projet_id) AS nombre_projets_actifs,
    COALESCE(SUM(a.taux_occupation), 0) AS taux_occupation_total
FROM consultants c
LEFT JOIN affectations a ON c.id = a.consultant_id 
    AND a.date_debut <= CURDATE() 
    AND (a.date_fin IS NULL OR a.date_fin >= CURDATE())
GROUP BY c.id, c.prenom, c.nom, c.poste, c.statut, c.tarif_jour;

-- Vue 2 : Performance commerciale par client
CREATE VIEW v_performance_commerciale AS
SELECT 
    cl.id AS client_id,
    cl.nom_entreprise,
    cl.secteur,
    cl.taille,
    COUNT(DISTINCT p.id) AS nombre_projets,
    SUM(p.budget) AS budget_total,
    SUM(CASE WHEN p.statut = 'en_cours' THEN p.budget ELSE 0 END) AS budget_en_cours,
    SUM(CASE WHEN p.statut = 'termine' THEN p.budget ELSE 0 END) AS budget_termine,
    COUNT(DISTINCT f.id) AS nombre_factures,
    SUM(CASE WHEN f.statut = 'payee' THEN f.montant_ttc ELSE 0 END) AS ca_realise,
    SUM(CASE WHEN f.statut IN ('envoyee', 'en_retard') THEN f.montant_ttc ELSE 0 END) AS ca_en_attente
FROM clients cl
LEFT JOIN projets p ON cl.id = p.client_id
LEFT JOIN factures f ON p.id = f.projet_id
GROUP BY cl.id, cl.nom_entreprise, cl.secteur, cl.taille;

-- Vue 3 : Satisfaction client et tickets
CREATE VIEW v_satisfaction_client AS
SELECT 
    cl.id AS client_id,
    cl.nom_entreprise,
    COUNT(t.id) AS nombre_tickets,
    ROUND(AVG(t.note_satisfaction), 2) AS note_moyenne,
    ROUND(AVG(t.temps_resolution_heures), 1) AS temps_resolution_moyen_h,
    SUM(CASE WHEN t.statut IN ('resolu', 'ferme') THEN 1 ELSE 0 END) AS tickets_resolus,
    SUM(CASE WHEN t.statut IN ('nouveau', 'en_cours') THEN 1 ELSE 0 END) AS tickets_ouverts,
    SUM(CASE WHEN t.priorite = 'urgente' THEN 1 ELSE 0 END) AS tickets_urgents
FROM clients cl
LEFT JOIN tickets_support t ON cl.id = t.client_id
GROUP BY cl.id, cl.nom_entreprise;

-- Vue 4 : CA mensuel (pour les graphiques temporels)
CREATE VIEW v_ca_mensuel AS
SELECT 
    DATE_FORMAT(f.date_paiement, '%Y-%m') AS mois,
    COUNT(*) AS nombre_factures,
    SUM(f.montant_ttc) AS ca_total,
    AVG(f.montant_ttc) AS ca_moyen
FROM factures f
WHERE f.statut = 'payee'
GROUP BY DATE_FORMAT(f.date_paiement, '%Y-%m')
ORDER BY mois;

-- ===================================
-- FIN DU SCRIPT
-- ===================================