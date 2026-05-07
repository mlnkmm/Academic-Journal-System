use Dziennik_projekt;
# tworzenie tabel 
CREATE TABLE osoby (
    id_osoby INT AUTO_INCREMENT PRIMARY KEY,
    imie VARCHAR(50) NOT NULL,
    nazwisko VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    rola ENUM('student', 'wykladowca') NOT NULL
);
CREATE TABLE studenci (
    id_studenta INT PRIMARY KEY,
    nr_indeksu VARCHAR(15) UNIQUE NOT NULL,
    grupa_dziekanska VARCHAR(10),
    FOREIGN KEY (id_studenta) REFERENCES osoby(id_osoby) ON DELETE CASCADE
);
CREATE TABLE wykladowcy (
    id_wykladowcy INT PRIMARY KEY,
    tytul_naukowy VARCHAR(50),
    FOREIGN KEY (id_wykladowcy) REFERENCES osoby(id_osoby) ON DELETE CASCADE
);
CREATE TABLE przedmioty (
    id_przedmiotu INT AUTO_INCREMENT PRIMARY KEY,
    nazwa_przedmiotu VARCHAR(100) NOT NULL,
    id_prowadzacego INT,
    FOREIGN KEY (id_prowadzacego) REFERENCES wykladowcy(id_wykladowcy)
);
CREATE TABLE zajecia (
    id_zajec INT AUTO_INCREMENT PRIMARY KEY,
    id_przedmiotu INT,
    data_zajec DATE NOT NULL,
    typ_zajec ENUM('wyklad', 'laboratorium') NOT NULL,
    temat VARCHAR(255) NOT NULL,
    opis_tematu TEXT, -- To pole będzie analizowane wektorowo
    wektor_tematu TEXT, -- Tu zapiszemy embeddingi (np. JSON z liczbami)
    FOREIGN KEY (id_przedmiotu) REFERENCES przedmioty(id_przedmiotu)
);
CREATE TABLE oceny (
    id_oceny INT AUTO_INCREMENT PRIMARY KEY,
    id_studenta INT NOT NULL,
    id_zajec INT NOT NULL,
    wartosc DECIMAL(2,1) NOT NULL, -- Oceny: 2.0, 3.0, 3.5 itd.
    termin INT DEFAULT 1,          -- 1 = pierwszy termin, 2 = poprawka
    FOREIGN KEY (id_studenta) REFERENCES studenci(id_studenta),
    FOREIGN KEY (id_zajec) REFERENCES zajecia(id_zajec)
);