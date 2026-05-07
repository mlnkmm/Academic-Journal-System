
import mysql.connector
import string
import pandas as pd
import datetime
import warnings
warnings.filterwarnings('ignore', category=UserWarning)


def polacz_z_bazą():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='zaQ2001@',  # Twoje hasło
            database='Dziennik_projekt'
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Błąd połączenia z MySQL: {err}")
        return None
def logowanie():
    print("\n" + "=" * 40)
    print("   SYSTEM DZIENNIKA - LOGOWANIE")
    print("=" * 40)

    login_input = input("Login (np. mm): ").lower().strip()
    haslo_input = input("Hasło (np. mm111): ").strip()

    conn = polacz_z_bazą()
    if not conn:
        return None

    cursor = conn.cursor(dictionary=True)


    query = """
            SELECT d.id_osoby, d.rola, o.imie, o.nazwisko
            FROM dostepy d
                     JOIN osoba o ON d.id_osoby = o.id_osoby
            WHERE d.login = %s \
              AND d.haslo = %s \
            """

    cursor.execute(query, (login_input, haslo_input))
    user_data = cursor.fetchone()

    conn.close()

    if user_data:
        print(f"\n[OK] Zalogowano pomyślnie!")
        print(f"Użytkownik: {user_data['imie']} {user_data['nazwisko']}")
        print(f"Rola: {user_data['rola'].upper()}")
        return user_data  # Zwracamy dane, aby wiedzieć, który panel otworzyć
    else:
        print("\n[BŁĄD] Nieprawidłowy login lub hasło!")
        return None

def menu_wykladowcy(user_data):
    while True:
        print("\n" + "=" * 60)
        print(f"PANEL WYKŁADOWCY: {user_data['imie']} {user_data['nazwisko']}")
        print("=" * 60)
        print("1. Zarządzaj ocenami (Widok / Zmiana)")
        print("2. Generuj grupy projektowe (Matchmaking)")
        print("3. Diagnostyka (Analiza trudności)")
        print("4. Podsumowanie semestru (Wynik końcowy)")
        print("0. Wyloguj")
        print("-" * 60)

        wybor = input("Wybierz opcję: ")

        if wybor == '1':
            zarzadzaj_ocenami(user_data)
        elif wybor == '2':
            generuj_grupy_projektowe(user_data)
        elif wybor == '3':
            najgorszy_temat_studenta(user_data)
        elif wybor == '4':
            podsumowanie_semestralne(user_data)
        elif wybor == '0':
            print("\nWylogowywanie...")
            break
def menu_studenta(user_data):
    while True:
        print("\n" + "═" * 60)
        print(f" PANEL STUDENTA: {user_data['imie']} {user_data['nazwisko']} ".center(60, '═'))
        print("═" * 60)
        print("1. Wyświetl oceny wg PRZEDMIOTU")
        print("2. Wyświetl oceny wg FORMATU ZAJĘĆ (np. tylko Laboratoria)")
        print("0. Wyloguj")
        print("-" * 60)

        wybor = input("Wybór: ")
        if wybor == '1':
            pokaz_moje_oceny(user_data, filtr="przedmiot")
        elif wybor == '2':
            pokaz_moje_oceny(user_data, filtr="format")
        elif wybor == '0':
            break

def zarzadzaj_ocenami(user_data):
    while True:
        conn = polacz_z_bazą()
        if not conn: return
        cursor = conn.cursor(dictionary=True, buffered=True)

        try:
            cursor.execute("SELECT id_wykladowcy FROM wykladowca WHERE id_osoby = %s", (user_data['id_osoby'],))
            row_w = cursor.fetchone()
            if not row_w: break
            id_w = row_w['id_wykladowcy']

            cursor.execute("SELECT id_przedmiotu, nazwa_przedmiotu FROM przedmiot WHERE id_wykladowcy = %s", (id_w,))
            przedmioty = cursor.fetchall()

            print("\n" + "═" * 60)
            print("  ZARZĄDZANIE OCENAMI - WYBÓR PRZEDMIOTU  ".center(60, '═'))
            for i, p in enumerate(przedmioty):
                print(f"{i + 1}. {p['nazwa_przedmiotu']}")
            print("#. POWRÓT NA GŁÓWNE MENU")
            print("0. POWRÓT")
            print("═" * 60)

            wyb_p = input("\nWybierz przedmiot: ")

            if wyb_p == '#': return
            if wyb_p == '0' or not wyb_p.isdigit(): break

            sel_idx = int(wyb_p) - 1
            if not (0 <= sel_idx < len(przedmioty)): continue
            id_p, nazwa_p = przedmioty[sel_idx]['id_przedmiotu'], przedmioty[sel_idx]['nazwa_przedmiotu']

            while True:
                print(f"\n>>> AKTYWNY PRZEDMIOT: {nazwa_p}")
                print("1. Widok według TEMATU (Lista grupy)")
                print("2. Widok według STUDENTA ")
                print("#. POWRÓT NA GŁÓWNE MENU")
                print("0. Wstecz (Zmiana przedmiotu)")

                tryb = input("Wybór: ")

                if tryb == '#': return
                if tryb == '0': break

                # --- TRYB 1: WEDŁUG TEMATU ---
                if tryb == '1':
                    mapa_f = {'lab': 'Laboratorium', 'projekt': 'Projekt', 'egzamin': 'Egzamin'}
                    formaty = ['lab', 'projekt', 'egzamin']

                    print("\nWybierz format zajęć:")
                    for i, f in enumerate(formaty):
                        print(f"{i + 1}. {mapa_f[f]}")

                    f_wyb = input("Wybór (0-wstecz, #-menu główne): ")
                    if f_wyb == '#': return
                    if f_wyb == '0' or not f_wyb.isdigit() or int(f_wyb) > 3: continue
                    f_tech = formaty[int(f_wyb) - 1]

                    cursor.execute("SELECT id_temat, temat FROM tematy WHERE id_przedmiotu = %s AND forma_zajec = %s",
                                   (id_p, f_tech))
                    tematy = cursor.fetchall()
                    if not tematy:
                        print(f"Brak tematów dla: {mapa_f[f_tech]}")
                        continue

                    for i, t in enumerate(tematy):
                        print(f"{i + 1}. {t['temat']}")

                    wyb_t = input("Wybierz temat (0-wstecz): ")
                    if wyb_t == '0': continue
                    if not wyb_t.isdigit() or int(wyb_t) > len(tematy): continue
                    id_t = tematy[int(wyb_t) - 1]['id_temat']

                    query_t = """SELECT os.imie, os.nazwisko, o.ocena, o.ID_OCENY
                                 FROM ocena o \
                                          JOIN student s ON o.ID_STUDENTA = s.id_studenta \
                                          JOIN osoba os ON s.id_osoby = os.id_osoby \
                                          JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                                 WHERE z.id_temat = %s"""
                    df_t = pd.read_sql(query_t, conn, params=(id_t,))

                    print(f"\n--- LISTA OCEN: {tematy[int(wyb_t) - 1]['temat']} ---")
                    print(df_t[['imie', 'nazwisko', 'ocena']].to_string(index=False))

                    if not df_t.empty and input("\nCzy poprawić ocenę z tej listy? (t/n): ").lower() == 't':
                        edycja_oceny_z_listy(conn, cursor, df_t)
                        conn.commit()
                        print("OCENA ZMIENIONA POMYŚLNIE!")

                # --- TRYB 2: ARKUSZ STUDENTA ---
                if tryb == '2':
                    cursor.execute("""SELECT DISTINCT s.id_studenta, os.imie, os.nazwisko
                                      FROM student s
                                               JOIN osoba os ON s.id_osoby = os.id_osoby
                                               JOIN ocena o ON s.id_studenta = o.ID_STUDENTA
                                               JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                                               JOIN tematy t ON z.id_temat = t.id_temat
                                      WHERE t.id_przedmiotu = %s""", (id_p,))
                    studenci = cursor.fetchall()
                    for i, s in enumerate(studenci): print(f"{i + 1}. {s['imie']} {s['nazwisko']}")

                    wyb_s = input("\nWybierz studenta (0-wstecz, #-menu główne): ")
                    if wyb_s == '#': return
                    if wyb_s == '0' or not wyb_s.isdigit(): continue

                    sel_s = studenci[int(wyb_s) - 1]
                    id_s = sel_s['id_studenta']

                    # Pobieranie ocen i danych o formacie zajęć
                    query_s = """SELECT t.forma_zajec,
                                        CASE t.forma_zajec
                                            WHEN 'lab' THEN 'Laboratorium'
                                            WHEN 'projekt' THEN 'Projekt'
                                            WHEN 'egzamin' THEN 'Egzamin'
                                            END as 'Format',
                                        t.temat as 'Temat', \
                                        o.ocena as 'Ocena', \
                                        o.ID_OCENY, \
                                        o.ID_ZAJECIA
                                 FROM ocena o
                                          JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                                          JOIN tematy t ON z.id_temat = t.id_temat
                                 WHERE o.ID_STUDENTA = %s \
                                   AND t.id_przedmiotu = %s
                                 ORDER BY FIELD(t.forma_zajec, 'lab', 'projekt', 'egzamin')"""
                    df_s = pd.read_sql(query_s, conn, params=(id_s, id_p))

                    # Szukanie partnera projektowego
                    partner = "Brak grupy"
                    if 'projekt' in df_s['forma_zajec'].values:
                        id_zaj_proj = df_s[df_s['forma_zajec'] == 'projekt'].iloc[0]['ID_ZAJECIA']
                        cursor.execute("""SELECT os.imie, os.nazwisko
                                          FROM ocena o
                                                   JOIN student s ON o.ID_STUDENTA = s.id_studenta
                                                   JOIN osoba os ON s.id_osoby = os.id_osoby
                                          WHERE o.ID_ZAJECIA = %s
                                            AND o.ID_STUDENTA != %s""",
                                       (id_zaj_proj, id_s))
                        p_row = cursor.fetchone()
                        if p_row: partner = f"{p_row['imie']} {p_row['nazwisko']}"

                    # Rysowanie Arkusza
                    print("\n" + "╔" + "═" * 75 + "╗")
                    print("║" + f" ARKUSZ: {sel_s['imie']} {sel_s['nazwisko']} ".center(75, ' ') + "║")
                    print("╠" + "═" * 18 + "╦" + "═" * 45 + "╦" + "═" * 9 + "╣")
                    print(f"║ {'FORMAT ZAJĘĆ':<16} ║ {'TEMAT':<43} ║ {'OCENA':<7} ║")
                    print("╠" + "═" * 18 + "╬" + "═" * 45 + "╬" + "═" * 9 + "╣")
                    for _, row in df_s.iterrows():
                        f, t, o = str(row['Format'])[:16], str(row['Temat'])[:43], str(row['Ocena'])
                        print(f"║ {f:<16} ║ {t:<43} ║ {o:<7} ║")
                    print("╚" + "═" * 18 + "╩" + "═" * 45 + "╩" + "═" * 9 + "╝")

                    # Obliczanie średnich i ocena końcowa wg Twojej zasady
                    sr_p = df_s[df_s['forma_zajec'].isin(['lab', 'projekt'])]['Ocena'].mean() or 0
                    sr_w = df_s[df_s['forma_zajec'] == 'egzamin']['Ocena'].mean() or 0

                    ocena_p = zaokraglij_do_skali(sr_p)
                    ocena_w = zaokraglij_do_skali(sr_w)

                    # Zasada: brak zaliczenia którejkolwiek części (ocena 2.0) skutkuje 2.0 na koniec
                    if ocena_p == 2.0 or ocena_w == 2.0:
                        ocena_final = 2.0
                    else:
                        ocena_final = zaokraglij_do_skali(df_s['Ocena'].mean())

                    print(f" PARTNER: {partner} ".center(77))
                    print(f" OCENA PRAKTYKA: {ocena_p} | OCENA WYKŁAD: {ocena_w} ".center(77))
                    print(f" FINALNA OCENA SEMESTRALNA: {ocena_final} ".center(77))
                    print("═" * 77)

                    if not df_s.empty and input("\nCzy poprawić ocenę? (t/n): ").lower() == 't':
                        edycja_oceny_z_listy(conn, cursor, df_s)



        except Exception as e:
            print(f"Błąd modułu ocen: {e}")
            break
        finally:
            cursor.close()
            conn.close()
def najgorszy_temat_studenta(user_data):

    while True:
        conn = polacz_z_bazą()
        if not conn: return
        cursor = conn.cursor(dictionary=True, buffered=True)

        try:
            cursor.execute("SELECT id_wykladowcy FROM wykladowca WHERE id_osoby = %s", (user_data['id_osoby'],))
            row_w = cursor.fetchone()
            if not row_w: break
            id_w = row_w['id_wykladowcy']

            print("\n" + "═" * 85)
            print("  [ MENU DIAGNOSTYKI I ANALIZY TRUDNOŚCI ]  ".center(85, '═'))
            print("1. Analiza problemów konkretnego STUDENTA (Wyniki < 3.5)")
            print("2. Ranking trudności TEMATÓW (Cała grupa)")
            print("0. POWRÓT NA GŁÓWNE MENU")
            print("═" * 85)

            wybor = input("Wybór: ")

            if wybor == '0':
                break  # Wyjście do menu głównego

            # --- OPCJA 1: ANALIZA INDYWIDUALNA ---
            elif wybor == '1':
                while True:
                    cursor.execute("""
                                   SELECT DISTINCT s.id_studenta, os.imie, os.nazwisko
                                   FROM student s
                                            JOIN osoba os ON s.id_osoby = os.id_osoby
                                            JOIN ocena o ON s.id_studenta = o.ID_STUDENTA
                                            JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                                            JOIN tematy t ON z.id_temat = t.id_temat
                                            JOIN przedmiot p ON t.id_przedmiotu = p.id_przedmiotu
                                   WHERE p.id_wykladowcy = %s
                                   """, (id_w,))
                    studenci = cursor.fetchall()

                    print("\n[ LISTA STUDENTÓW ]")
                    for i, s in enumerate(studenci):
                        print(f"{i + 1}. {s['imie']} {s['nazwisko']}")
                    print("0. Wróć")

                    wyb_s = input("\nWybierz studenta: ")
                    if wyb_s == '0': break

                    if wyb_s.isdigit() and 0 < int(wyb_s) <= len(studenci):
                        sel_s = studenci[int(wyb_s) - 1]

                        # Pobieranie pełnych TEMATÓW ze średnią < 3.5
                        query_s = """
                                  SELECT t.temat                as 'Temat', \
                                         ROUND(AVG(o.ocena), 2) as 'Srednia',
                                         COUNT(o.ocena)         as 'Ilosc'
                                  FROM ocena o \
                                           JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia \
                                           JOIN tematy t ON z.id_temat = t.id_temat
                                  WHERE o.ID_STUDENTA = %s \
                                  GROUP BY t.temat
                                  HAVING Srednia < 3.5 \
                                  ORDER BY Srednia ASC \
                                  """
                        df_s = pd.read_sql(query_s, conn, params=(sel_s['id_studenta'],))

                        print("\n" + "╟" + "─" * 70 + "╢")
                        print(f" TEMATY DO POPRAWY: {sel_s['imie']} {sel_s['nazwisko']} ".center(72))
                        print("╟" + "─" * 33 + "┬" + "─" * 12 + "┬" + "─" * 21 + "╢")
                        print(f"║ {'TEMAT ZAJĘĆ':<31} │ {'ŚREDNIA':<10} │ {'STATUS':<19} ║")
                        print("╟" + "─" * 33 + "┼" + "─" * 12 + "┼" + "─" * 21 + "╢")

                        if df_s.empty:
                            print("║" + "BRAK TEMATÓW PONIŻEJ 3.5 - DOBRE WYNIKI".center(70) + "║")
                        else:
                            for _, r in df_s.iterrows():
                                status = "KRYTYCZNY (2.0)" if r['Srednia'] <= 2.0 else "DO POPRAWY"
                                print(f"║ {str(r['Temat'])[:31]:<31} │ {r['Srednia']:<10} │ {status:<19} ║")
                        print("╙" + "─" * 33 + "┴" + "─" * 12 + "┴" + "─" * 21 + "╜")

                        print("\n[1] Inny student | [0] Menu diagnostyki")
                        if input("Wybór: ") == '0': break

            # --- OPCJA 2: RANKING CAŁEJ GRUPY ---
            elif wybor == '2':
                # Zapytanie o pełne TEMATY z podliczeniem ocen 2.0 (4. kolumna)
                query_g = """
                          SELECT t.temat                                        as 'Temat_Zajec', \
                                 CASE t.forma_zajec \
                                     WHEN 'lab' THEN 'Laboratorium' \
                                     WHEN 'projekt' THEN 'Projekt' \
                                     ELSE 'Egzamin' \
                                     END                                        as 'Format', \
                                 ROUND(AVG(o.ocena), 2)                         as 'Srednia', \
                                 SUM(CASE WHEN o.ocena = 2.0 THEN 1 ELSE 0 END) as 'Ilosc_2_0'
                          FROM ocena o
                                   JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                                   JOIN tematy t ON z.id_temat = t.id_temat
                                   JOIN przedmiot p ON t.id_przedmiotu = p.id_przedmiotu
                          WHERE p.id_wykladowcy = %s
                          GROUP BY t.temat, t.forma_zajec
                          ORDER BY Srednia ASC \
                          """
                df_g = pd.read_sql(query_g, conn, params=(id_w,))

                # RYSOWANIE TABELI Z NAGŁÓWKAMI
                print("\n" + "╔" + "═" * 84 + "╗")
                print("║" + " RANKING TRUDNOŚCI TEMATÓW: OD NAJNIŻSZEJ ŚREDNIEJ ".center(84) + "║")
                print("╠" + "═" * 32 + "╦" + "═" * 15 + "╦" + "═" * 15 + "╦" + "═" * 18 + "╣")
                # Wyjaśnienie nagłówków: 4. kolumna to liczba osób z oceną 2.0
                print(f"║ {'TEMAT ZAJĘĆ':<30} ║ {'FORMAT':<13} ║ {'ŚREDNIA':<13} ║ {'OSOBY DO POPRAWY':<16} ║")
                print("╠" + "═" * 32 + "╬" + "═" * 15 + "╬" + "═" * 15 + "╬" + "═" * 18 + "╣")

                for _, r in df_g.iterrows():
                    alert = "!" if r['Srednia'] < 3.0 else " "
                    temat = str(r['Temat_Zajec'])[:30]
                    print(
                        f"║ {temat:<30} ║ {r['Format']:<13} ║ {alert} {r['Srednia']:<11} ║ {int(r['Ilosc_2_0']):<16} ║")

                print("╚" + "═" * 32 + "╩" + "═" * 15 + "╩" + "═" * 15 + "╩" + "═" * 18 + "╝")

                print("\n[0] Powrót")
                while input("Wybór: ") != '0': pass

        except Exception as e:
            print(f"Błąd: {e}")
            break
        finally:
            cursor.close()
            conn.close()
def generuj_grupy_projektowe(user_data):
    conn = polacz_z_bazą()
    if not conn: return
    # Buffered=True zapobiega błędom przy zapisywaniu wielu rekordów
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        # Pobranie ID wykładowcy
        cursor.execute("SELECT id_wykladowcy FROM wykladowca WHERE id_osoby = %s", (user_data['id_osoby'],))
        row_w = cursor.fetchone()
        if not row_w: return
        id_w = row_w['id_wykladowcy']

        # 1. Pobieranie danych studentów (Ranking od najlepszych średnich)
        query = """
                SELECT s.id_studenta, \
                       os.imie, \
                       os.nazwisko,
                       GROUP_CONCAT(CONCAT(t.Keyword, ': ', o.ocena) SEPARATOR '; ') as szczegoly_lab,
                       AVG(o.ocena)                                                  as srednia_studenta
                FROM student s
                         JOIN osoba os ON s.id_osoby = os.id_osoby
                         JOIN ocena o ON s.id_studenta = o.ID_STUDENTA
                         JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                         JOIN tematy t ON z.id_temat = t.id_temat
                WHERE t.id_przedmiotu IN (SELECT id_przedmiotu FROM przedmiot WHERE id_wykladowcy = %s)
                  AND t.forma_zajec = 'lab'
                GROUP BY s.id_studenta
                ORDER BY srednia_studenta DESC
                """
        cursor.execute(query, (id_w,))
        studenci = cursor.fetchall()

        if len(studenci) < 2:
            print("\n[!] Brak wystarczającej liczby studentów do stworzenia grup.")
            return

        # 2. Tworzenie struktury grup (Strategia: Najlepsi z najlepszymi)
        nazwy_literowe = list(string.ascii_uppercase)
        grupy_lista = []
        for i in range(0, len(studenci) - 1, 2):
            idx = i // 2
            s1, s2 = studenci[i], studenci[i + 1]

            # Obliczenie prognozy grupy wg Twojej skali
            sr_pary = (s1['srednia_studenta'] + s2['srednia_studenta']) / 2
            prognoza = zaokraglij_do_skali(sr_pary)

            grupy_lista.append({
                'LP': idx + 1,
                'GRUPA': f"Grupa {nazwy_literowe[idx] if idx < 26 else idx + 1}",
                'UCZESTNICY': f"{s1['imie']} {s1['nazwisko']} | {s2['imie']} {s2['nazwisko']}",
                'PROGNOZA': prognoza,
                'dane_s1': s1,
                'dane_s2': s2
            })

        # --- GŁÓWNA TABELA PRZYDZIAŁU
        print("\n" + "╔" + "═" * 85 + "╗")
        print("║" + " ARKUSZ PRZYDZIAŁU GRUP I PROGNOZOWANYCH OCEN ".center(85) + "║")
        print("╠" + "═" * 4 + "╦" + "═" * 15 + "╦" + "═" * 48 + "╦" + "═" * 12 + "╣")
        print(f"║ {'LP':<2} ║ {'NAZWA GRUPY':<13} ║ {'UCZESTNICY':<46} ║ {'PROGNOZA':<10} ║")
        print("╠" + "═" * 4 + "╬" + "═" * 15 + "╬" + "═" * 48 + "╬" + "═" * 12 + "╣")
        for g in grupy_lista:
            print(f"║ {g['LP']:<2} ║ {g['GRUPA']:<13} ║ {g['UCZESTNICY']:<46} ║ {g['PROGNOZA']:<10} ║")
        print("╚" + "═" * 4 + "╩" + "═" * 15 + "╩" + "═" * 48 + "╩" + "═" * 12 + "╝")

        # 3. MENU INTERAKTYWNE
        while True:
            print("\n[MENU]: 1. Szczegółowy arkusz ocen pary | 2. Zapisz/Nadpisz oceny w bazie | 0. Wstecz")
            wybor = input("Wybór: ")

            if wybor == '0':
                break

            elif wybor == '1':
                nr = input("Podaj LP grupy: ")
                if nr.isdigit() and 0 < int(nr) <= len(grupy_lista):
                    g = grupy_lista[int(nr) - 1]
                    s1, s2 = g['dane_s1'], g['dane_s2']

                    # Wyświetlanie średnich cząstkowych pary
                    print(f"\n[ ANALIZA GRUPY: {g['GRUPA']} ]")
                    print(f"- {s1['imie']} {s1['nazwisko']}: Średnia z Lab = {round(s1['srednia_studenta'], 2)}")
                    print(f"- {s2['imie']} {s2['nazwisko']}: Średnia z Lab = {round(s2['srednia_studenta'], 2)}")
                    print(f"- PROGNOZOWANA OCENA PROJEKTOWA: {g['PROGNOZA']}")
                    print("-" * 65)
                else:
                    print("[!] Błędny numer LP.")

            elif wybor == '2':
                # Pobranie ID zajęcia projektowego
                cursor.execute("""SELECT z.id_zajecia
                                  FROM zajecia z
                                           JOIN tematy t ON z.id_temat = t.id_temat
                                  WHERE t.forma_zajec = 'projekt'
                                  LIMIT 1""")
                res_z = cursor.fetchone()
                if not res_z:
                    print("[!] Brak zdefiniowanego tematu 'projekt' w bazie.")
                    continue

                id_proj = res_z['id_zajecia']
                dzis = datetime.date.today().strftime('%Y-%m-%d')

                for g in grupy_lista:
                    for s in [g['dane_s1'], g['dane_s2']]:
                        id_o = f"{s['id_studenta']}_PROJ_{id_proj}"
                        sql = """INSERT INTO ocena (ID_OCENY, ID_STUDENTA, ID_ZAJECIA, ocena, termin)
                                 VALUES (%s, %s, %s, %s, %s)
                                 ON DUPLICATE KEY UPDATE ocena  = VALUES(ocena), \
                                                         termin = VALUES(termin)"""
                        cursor.execute(sql, (id_o, s['id_studenta'], id_proj, g['PROGNOZA'], dzis))

                conn.commit()
                print(f"\n[SUKCES] Prognozy zostały zapisane w bazie danych.")
                break

    except Exception as e:
        print(f"Błąd krytyczny: {e}")
    finally:
        cursor.close()
        conn.close()
def podsumowanie_semestralne(user_data):

    while True:
        conn = polacz_z_bazą()
        if not conn: return
        cursor = conn.cursor(dictionary=True, buffered=True)

        try:
            # 1. Wybór przedmiotu
            cursor.execute("SELECT id_wykladowcy FROM wykladowca WHERE id_osoby = %s", (user_data['id_osoby'],))
            row_w = cursor.fetchone()
            if not row_w: break
            id_w = row_w['id_wykladowcy']

            cursor.execute("SELECT id_przedmiotu, nazwa_przedmiotu FROM przedmiot WHERE id_wykladowcy = %s", (id_w,))
            przedmioty = cursor.fetchall()

            print("\n" + "═" * 85)
            print("  ARKUSZ PODSUMOWANIA SEMESTRALNEGO  ".center(85, '═'))
            for i, p in enumerate(przedmioty):
                print(f"{i + 1}. {p['nazwa_przedmiotu']}")
            print("0. POWRÓT NA GŁÓWNE MENU")
            print("═" * 85)

            wyb_p = input("Wybierz przedmiot: ")
            if wyb_p == '0': break
            if not wyb_p.isdigit() or int(wyb_p) > len(przedmioty): continue

            sel_p = przedmioty[int(wyb_p) - 1]
            id_p, nazwa_p = sel_p['id_przedmiotu'], sel_p['nazwa_przedmiotu']

            # 2. Pobranie danych
            query = """
                    SELECT s.id_studenta, os.imie, os.nazwisko, t.forma_zajec, o.ocena
                    FROM ocena o
                             JOIN student s ON o.ID_STUDENTA = s.id_studenta
                             JOIN osoba os ON s.id_osoby = os.id_osoby
                             JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                             JOIN tematy t ON z.id_temat = t.id_temat
                    WHERE t.id_przedmiotu = %s \
                    """
            df_all = pd.read_sql(query, conn, params=(id_p,))

            if df_all.empty:
                print("\n[!] Brak ocen dla tego przedmiotu.")
                continue

            # 3. Obliczanie ocen z rygorem zaliczenia obu części
            wyniki = []
            for sid in df_all['id_studenta'].unique():
                ds = df_all[df_all['id_studenta'] == sid]

                # Średnie i mapowanie na skalę
                sr_praktyka = ds[ds['forma_zajec'].isin(['lab', 'projekt'])]['ocena'].mean() or 0
                sr_wyklad = ds[ds['forma_zajec'] == 'egzamin']['ocena'].mean() or 0
                sr_semestr = ds['ocena'].mean() or 0

                ocena_praktyka = zaokraglij_do_skali(sr_praktyka)
                ocena_wyklad = zaokraglij_do_skali(sr_wyklad)

                # --- LOGIKA BLOKADY  ---
                if ocena_praktyka == 2.0 or ocena_wyklad == 2.0:
                    ocena_koncowa = 2.0
                    status_info = "NIEZALICZONE"
                else:
                    ocena_koncowa = zaokraglij_do_skali(sr_semestr)
                    status_info = "ZALICZONE"

                wyniki.append({
                    'Student': f"{ds.iloc[0]['imie']} {ds.iloc[0]['nazwisko']}",
                    'Praktyka': ocena_praktyka,
                    'Wykłady': ocena_wyklad,
                    'OCENA KOŃC.': ocena_koncowa,
                    'Status': status_info
                })

            # 4. Wyświetlanie tabeli
            df_res = pd.DataFrame(wyniki).sort_values(by='Student')

            print("\n" + "╔" + "═" * 88 + "╗")
            print("║" + f" PROTOKÓŁ SEMESTRALNY: {nazwa_p} ".center(88) + "║")
            print("╠" + "═" * 25 + "╦" + "═" * 12 + "╦" + "═" * 12 + "╦" + "═" * 13 + "╦" + "═" * 22 + "╣")
            print(
                f"║ {'STUDENT':<23} ║ {'PRAKTYKA':<10} ║ {'WYKŁADY':<10} ║ {'OCENA KOŃC.':<11} ║ {'INFORMACJA':<20} ║")
            print("╠" + "═" * 25 + "╬" + "═" * 12 + "╬" + "═" * 12 + "╬" + "═" * 13 + "╬" + "═" * 22 + "╣")

            for _, r in df_res.iterrows():
                # Formatowanie koloru/tekstu dla 2.0
                print(
                    f"║ {r['Student']:<23} ║ {r['Praktyka']:^10} ║ {r['Wykłady']:^10} ║ {r['OCENA KOŃC.']:^11} ║ {r['Status']:<20} ║")

            print("╚" + "═" * 25 + "╩" + "═" * 12 + "╩" + "═" * 12 + "╩" + "═" * 13 + "╩" + "═" * 22 + "╝")

            print("\n[ MENU ]: 0. Powrót do wyboru przedmiotu")
            while input("Wybór: ") != '0': pass

        except Exception as e:
            print(f"Błąd: {e}")
            break
        finally:
            cursor.close()
            conn.close()

def edycja_oceny_z_listy(conn, cursor, df):

    for i, r in enumerate(df.values.tolist()):
        print(f"{i + 1}. {r[2]} (Obecna ocena: {r[3]})")

    wyb = input("Wybierz numer z listy: ")
    if not wyb.isdigit() or int(wyb) > len(df): return

    # Naprawa błędu 1292: traktujemy ID_OCENY jako tekst
    id_oceny_str = str(df.iloc[int(wyb) - 1]['ID_OCENY'])
    nowa = input("Wpisz nową ocenę (2, 3, 3.5, 4, 4.5, 5): ")

    try:
        # Wykonanie zapytania i jawny COMMIT
        sql = "UPDATE ocena SET ocena = %s WHERE CAST(ID_OCENY AS CHAR) = %s"
        cursor.execute(sql, (float(nowa), id_oceny_str))
        conn.commit()

        # Wymagany komunikat
        print("\n" + "!" * 40)
        print("  OCENA ZMIENIONA POMYŚLNIE!  ".center(40, '!'))
        print("!" * 40)
    except Exception as e:
        print(f"[BŁĄD ZAPISU]: {e}")
def zaokraglij_do_skali(srednia):

    if srednia < 3.0: return 2.0
    if srednia < 3.25: return 3.0
    if srednia < 3.75: return 3.5
    if srednia < 4.25: return 4.0
    if srednia < 4.75: return 4.5
    return 5.0
def rysuj_tabele_studenta(df_sub, naglowek, cursor, id_s):

    tytul = str(naglowek) if naglowek else "Brak Nazwy"

    print("\n" + "╔" + "═" * 75 + "╗")
    print("║" + f" ARKUSZ: {tytul} ".center(75, ' ') + "║")
    print("╠" + "═" * 15 + "╦" + "═" * 48 + "╦" + "═" * 9 + "╣")
    print(f"║ {'KATEGORIA':<13} ║ {'TEMAT / ZAGADNIENIE':<46} ║ {'OCENA':<7} ║")
    print("╠" + "═" * 15 + "╬" + "═" * 48 + "╬" + "═" * 9 + "╣")

    for _, row in df_sub.iterrows():
        # Wybór co wyświetlić w pierwszej kolumnie zależy od tego, co jest w nagłówku
        kat = row['Przedmiot'] if len(tytul) < 15 and row['Format'] in tytul else row['Format']
        print(f"║ {str(kat)[:13]:<13} ║ {str(row['Temat'])[:46]:<46} ║ {row['Ocena']:<7} ║")

    print("╚" + "═" * 15 + "╩" + "═" * 48 + "╩" + "═" * 9 + "╝")

    # Statystyki dla danej sekcji
    srednia = df_sub['Ocena'].mean()
    prognoza = zaokraglij_do_skali(srednia)
    print(f" ŚREDNIA W TEJ SEKCJI: {round(srednia, 2)} | PROGNOZA: {prognoza} ".center(77))
    print("═" * 77)

def pokaz_moje_oceny(user_data, filtr="przedmiot"):
    conn = polacz_z_bazą()
    if not conn: return
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        id_osoby = user_data['id_osoby']
        cursor.execute("SELECT id_studenta FROM student WHERE id_osoby = %s", (id_osoby,))
        id_s = cursor.fetchone()['id_studenta']

        # Główne zapytanie o oceny
        query = """SELECT p.nazwa_przedmiotu as 'Przedmiot', \
                          CASE t.forma_zajec \
                              WHEN 'lab' THEN 'Laboratorium' \
                              WHEN 'projekt' THEN 'Projekt' \
                              WHEN 'egzamin' THEN 'Egzamin' \
                              END            as 'Format', \
                          t.temat            as 'Temat', \
                          o.ocena            as 'Ocena', \
                          o.ID_ZAJECIA
                   FROM ocena o
                            JOIN zajecia z ON o.ID_ZAJECIA = z.id_zajecia
                            JOIN tematy t ON z.id_temat = t.id_temat
                            JOIN przedmiot p ON t.id_przedmiotu = p.id_przedmiotu
                   WHERE o.ID_STUDENTA = %s
                   ORDER BY p.nazwa_przedmiotu, FIELD(t.forma_zajec, 'lab', 'projekt', 'egzamin')"""

        df = pd.read_sql(query, conn, params=(id_s,))

        if df.empty:
            print("\nBrak wpisanych ocen.")
            return

        # --- OPCJA 1: GRUPOWANIE WG PRZEDMIOTU ---
        if filtr == "przedmiot":
            for przedmiot in df['Przedmiot'].unique():
                df_p = df[df['Przedmiot'] == przedmiot]
                rysuj_tabele_studenta(df_p, przedmiot, cursor, id_s)

        # --- OPCJA 2: GRUPOWANIE WG FORMATU ---
        elif filtr == "format":
            for f_zajec in df['Format'].unique():
                df_f = df[df['Format'] == f_zajec]
                rysuj_tabele_studenta(df_f, f_zajec, cursor, id_s)

    except Exception as e:
        print(f"Błąd: {e}")
    finally:
        cursor.close()
        conn.close()
        input("\nNaciśnij Enter...")


if __name__ == "__main__":
    uzytkownik = logowanie()

    if uzytkownik:
        rola = uzytkownik['rola'].lower()

        if rola == 'wykladowca':
            menu_wykladowcy(uzytkownik)
        elif rola == 'student':
            menu_studenta(uzytkownik) # Wywołanie nowego menu studenta
    else:
        print("\nBrak dostępu do systemu.")
