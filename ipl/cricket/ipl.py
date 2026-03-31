try:
    import mysql.connector
except ImportError:
    print("\n[ERROR] mysql-connector-python not found.")
    print("Please run: pip install mysql-connector-python")
    print("If you're in VS Code, ensure you've selected the correct Python interpreter (Ctrl+Shift+P > Python: Select Interpreter).")
    exit(1)
import random
import os
from typing import List, Tuple, Dict, Any, Optional

# --- Constants and Configuration ---
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sai@191191",
    "database": "ipl"
}

# Original 2025 Match Results
REAL_RESULTS_2025: Dict[int, Dict[str, Any]] = {
    1: {"teams": ("RCB", "KKR"), "winner": "RCB", "score1": "177/3", "score2": "174/8", "potm": "Krunal Pandya"},
    2: {"teams": ("SRH", "RR"), "winner": "SRH", "score1": "286/6", "score2": "242/6", "potm": "Ishan Kishan"},
    3: {"teams": ("MI", "CSK"), "winner": "MI", "score1": "149/1", "score2": "147/4", "potm": "Ryan Rickelton"},
    4: {"teams": ("DC", "LSG"), "winner": "DC", "score1": "211/9", "score2": "209/8", "potm": "Ashutosh Sharma"},
    5: {"teams": ("PBKS", "GT"), "winner": "PBKS", "score1": "243/5", "score2": "232/5", "potm": "Shreyas Iyer"},
    6: {"teams": ("KKR", "RR"), "winner": "KKR", "score1": "153/2", "score2": "151/9", "potm": "Quinton de Kock"},
    7: {"teams": ("LSG", "SRH"), "winner": "LSG", "score1": "193/5", "score2": "190/9", "potm": "Shardul Thakur"},
    8: {"teams": ("RCB", "CSK"), "winner": "RCB", "score1": "196/7", "score2": "146/8", "potm": "Rajat Patidar"},
    10: {"teams": ("DC", "SRH"), "winner": "DC", "score1": "166/3", "score2": "163", "potm": "Mitchell Starc"},
    11: {"teams": ("RR", "CSK"), "winner": "RR", "score1": "182/9", "score2": "176/6", "potm": "Nitish Rana"},
    12: {"teams": ("MI", "KKR"), "winner": "MI", "score1": "121/2", "score2": "116", "potm": "Ryan Rickelton"},
    13: {"teams": ("PBKS", "LSG"), "winner": "PBKS", "score1": "177/2", "score2": "171/7", "potm": "Prabhsimran Singh"},
    15: {"teams": ("KKR", "SRH"), "winner": "KKR", "score1": "200/6", "score2": "120", "potm": "Vaibhav Arora"},
    16: {"teams": ("LSG", "MI"), "winner": "LSG", "score1": "203/8", "score2": "191/5", "potm": "Digvesh Rathi"},
    17: {"teams": ("DC", "CSK"), "winner": "DC", "score1": "183/6", "score2": "158/5", "potm": "KL Rahul"},
    18: {"teams": ("RR", "PBKS"), "winner": "RR", "score1": "205/4", "score2": "155/9", "potm": "Jofra Archer"},
    21: {"teams": ("LSG", "KKR"), "winner": "LSG", "score1": "238/3", "score2": "234/7", "potm": "Nicholas Pooran"},
    22: {"teams": ("PBKS", "CSK"), "winner": "PBKS", "score1": "219/6", "score2": "201/5", "potm": "Priyansh Arya"},
    26: {"teams": ("LSG", "GT"), "winner": "LSG", "score1": "186/4", "score2": "180/6", "potm": "Aiden Markram"},
    27: {"teams": ("SRH", "PBKS"), "winner": "SRH", "score1": "247/2", "score2": "245/6", "potm": "Abhishek Sharma"},
    28: {"teams": ("RCB", "RR"), "winner": "RCB", "score1": "175/1", "score2": "173/4", "potm": "Phil Salt"},
    34: {"teams": ("PBKS", "RCB"), "winner": "PBKS", "score1": "98/5", "score2": "95/9", "potm": "Tim David"},
    51: {"teams": ("GT", "SRH"), "winner": "GT", "score1": "224/6", "score2": "186/6", "potm": "Prasidh Krishna"},
    52: {"teams": ("RCB", "CSK"), "winner": "RCB", "score1": "213/5", "score2": "211/5", "potm": "Romario Shepherd"},
    53: {"teams": ("KKR", "RR"), "winner": "KKR", "score1": "121", "score2": "120", "potm": "Andre Russell"},
    64: {"teams": ("LSG", "GT"), "winner": "LSG", "score1": "235/2", "score2": "202/9", "potm": "Mitchell Marsh"},
    67: {"teams": ("CSK", "GT"), "winner": "CSK", "score1": "230/5", "score2": "147", "potm": "Dewald Brevis"},
    68: {"teams": ("SRH", "KKR"), "winner": "SRH", "score1": "278/3", "score2": "168", "potm": "Heinrich Klaasen"},
    71: {"teams": ("RCB", "PBKS"), "winner": "RCB", "score1": "106/2", "score2": "101", "potm": "Suyash Sharma"}, # Q1
    72: {"teams": ("MI", "GT"), "winner": "MI", "score1": "228/5", "score2": "208/6", "potm": "Rohit Sharma"}, # Elim
    73: {"teams": ("PBKS", "MI"), "winner": "PBKS", "score1": "207/5", "score2": "203/6", "potm": "Shreyas Iyer"}, # Q2
    74: {"teams": ("RCB", "PBKS"), "winner": "RCB", "score1": "190/9", "score2": "184/7", "potm": "Krunal Pandya"}, # Final
}

TEAMS_DATA = {
    "CSK": ["MS Dhoni", "Ruturaj Gaikwad", "Shivam Dube", "Ravindra Jadeja", "Mitchell Santner", "Deepak Chahar", "Shardul Thakur", "Tushar Deshpande", "Maheesh Theekshana", "Matheesha Pathirana", "Daryl Mitchell"],
    "RCB": ["Virat Kohli", "Faf du Plessis", "Glenn Maxwell", "Rajat Patidar", "Mohammed Siraj", "Alzarri Joseph", "Yash Dayal", "Cameron Green", "Will Jacks", "Dinesh Karthik", "Mahipal Lomror"],
    "MI": ["Rohit Sharma", "Hardik Pandya", "Jasprit Bumrah", "Suryakumar Yadav", "Ishan Kishan", "Tilak Varma", "Tim David", "Gerald Coetzee", "Piyush Chawla", "Nuwan Thushara", "Romario Shepherd"],
    "KKR": ["Shreyas Iyer", "Sunil Narine", "Andre Russell", "Rinku Singh", "Venkatesh Iyer", "Varun Chakaravarthy", "Mitchell Starc", "Phil Salt", "Harshit Rana", "Ramandeep Singh", "Vaibhav Arora"],
    "RR": ["Sanju Samson", "Jos Buttler", "Yashasvi Jaiswal", "Riyan Parag", "Dhruv Jurel", "Ravichandran Ashwin", "Yuzvendra Chahal", "Trent Boult", "Sandeep Sharma", "Avesh Khan", "Shimron Hetmyer"],
    "SRH": ["Pat Cummins", "Travis Head", "Abhishek Sharma", "Heinrich Klaasen", "Aiden Markram", "Nitish Reddy", "Abdul Samad", "Mayank Markande", "Bhuvneshwar Kumar", "T Natarajan", "Marco Jansen"],
    "LSG": ["KL Rahul", "Nicholas Pooran", "Quinton de Kock", "Marcus Stoinis", "Ayush Badoni", "Krunal Pandya", "Ravi Bishnoi", "Naveen-ul-Haq", "Mohsin Khan", "Mayank Yadav", "Devdutt Padikkal"],
    "GT": ["Shubman Gill", "Rashid Khan", "Sai Sudharsan", "David Miller", "Rahul Tewatia", "Shahrukh Khan", "Vijay Shankar", "Mohit Sharma", "Umesh Yadav", "Noor Ahmad", "Spencer Johnson"],
    "DC": ["Rishabh Pant", "David Warner", "Mitchell Marsh", "Axar Patel", "Kuldeep Yadav", "Prithvi Shaw", "Tristan Stubbs", "Jake Fraser-McGurk", "Khaleel Ahmed", "Mukesh Kumar", "Ishant Sharma"],
    "PBKS": ["Shikhar Dhawan", "Sam Curran", "Liam Livingstone", "Jitesh Sharma", "Shashank Singh", "Prabhsimran Singh", "Arshdeep Singh", "Kagiso Rabada", "Harshal Patel", "Rahul Chahar", "Jonny Bairstow"]
}

# --- Database Setup ---
def setup_database():
    try:
        conn_config = DB_CONFIG.copy()
        db_name = conn_config.pop("database")
        conn = mysql.connector.connect(**conn_config)
        cursor = conn.cursor()
        
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        cursor.execute(f"USE {db_name}")
        
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("DROP TABLE IF EXISTS match_player_stats")
        cursor.execute("DROP TABLE IF EXISTS matches")
        cursor.execute("DROP TABLE IF EXISTS players")
        cursor.execute("DROP TABLE IF EXISTS teams")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teams (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) UNIQUE,
                wins INT DEFAULT 0,
                losses INT DEFAULT 0,
                points INT DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS players (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                team_id INT,
                runs INT DEFAULT 0,
                balls INT DEFAULT 0,
                strike_rate FLOAT DEFAULT 0.0,
                fifties INT DEFAULT 0,
                hundreds INT DEFAULT 0,
                fours INT DEFAULT 0,
                sixes INT DEFAULT 0,
                wickets INT DEFAULT 0,
                overs FLOAT DEFAULT 0.0,
                runs_conceded INT DEFAULT 0,
                economy FLOAT DEFAULT 0.0,
                FOREIGN KEY (team_id) REFERENCES teams(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS matches (
                id INT AUTO_INCREMENT PRIMARY KEY,
                team1_id INT,
                team2_id INT,
                winner_id INT,
                match_type VARCHAR(50),
                score1 VARCHAR(20),
                score2 VARCHAR(20),
                FOREIGN KEY (team1_id) REFERENCES teams(id),
                FOREIGN KEY (team2_id) REFERENCES teams(id),
                FOREIGN KEY (winner_id) REFERENCES teams(id)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS match_player_stats (
                id INT AUTO_INCREMENT PRIMARY KEY,
                match_id INT,
                player_id INT,
                runs INT,
                balls INT,
                fours INT,
                sixes INT,
                wickets INT,
                runs_conceded INT,
                overs FLOAT,
                FOREIGN KEY (match_id) REFERENCES matches(id),
                FOREIGN KEY (player_id) REFERENCES players(id)
            )
        ''')
        
        for team_name, players in TEAMS_DATA.items():
            cursor.execute('INSERT INTO teams (name) VALUES (%s)', (team_name,))
            team_id = cursor.lastrowid
            for player_name in players:
                cursor.execute('INSERT INTO players (name, team_id) VALUES (%s, %s)', (player_name, team_id))
                
        conn.commit()
        return conn
    except mysql.connector.Error as err:
        print(f"MySQL Error: {err}")
        exit(1)

# --- Simulation Logic ---

def play_innings_sim(batters_list: List[Any], bowlers_list: List[Any], target_to_beat: int = 9999) -> Tuple[int, int, Dict[int, Any]]:
    total_runs: int = 0
    wickets: int = 0
    match_stats: Dict[int, Any] = {}
    for p in batters_list + bowlers_list:
        match_stats[p[0]] = {
            'runs': 0, 'balls': 0, 'fours': 0, 'sixes': 0, 
            'fifties': 0, 'hundreds': 0, 'wickets': 0, 'runs_conceded': 0, 'overs': 0
        }
    active_batters: List[Any] = [batters_list[0], batters_list[1]]
    next_idx: int = 2
    for over in range(20):
        if wickets >= 10 or total_runs > target_to_beat: break
        bowler_item = random.choice(bowlers_list)
        match_stats[bowler_item[0]]['overs'] += 1
        for ball in range(6):
            if wickets >= 10 or total_runs > target_to_beat: break
            striker_item = active_batters[0]
            match_stats[striker_item[0]]['balls'] += 1
            outcome_str = random.choices(['0', '1', '2', '4', '6', 'W'], weights=[30, 40, 10, 10, 5, 5])[0]
            if outcome_str == 'W':
                wickets += 1
                match_stats[bowler_item[0]]['wickets'] += 1
                if next_idx < len(batters_list):
                    active_batters[0] = batters_list[next_idx]
                    next_idx += 1
            else:
                val = int(outcome_str)
                total_runs += val
                match_stats[striker_item[0]]['runs'] += val
                match_stats[bowler_item[0]]['runs_conceded'] += val
                if val == 4: match_stats[striker_item[0]]['fours'] += 1
                if val == 6: match_stats[striker_item[0]]['sixes'] += 1
                if val % 2 != 0:
                    active_batters[0], active_batters[1] = active_batters[1], active_batters[0]
        active_batters[0], active_batters[1] = active_batters[1], active_batters[0]
    for b_id, s in match_stats.items():
        if s['runs'] >= 100: s['hundreds'] = 1
        elif s['runs'] >= 50: s['fifties'] = 1
    return total_runs, wickets, match_stats

def play_innings_target(match_stats: Dict[int, Any], batters_list: List[Any], bowlers_list: List[Any], target_runs: int, target_wickets: int) -> None:
    runs_left = target_runs
    for i in range(min(4, len(batters_list))):
        p_id = batters_list[i][0]
        r = random.randint(0, min(runs_left, 80)) if i < 3 else runs_left
        match_stats[p_id]['runs'] = r
        match_stats[p_id]['balls'] = max(1, int(r * 0.85))
        if r >= 100: match_stats[p_id]['hundreds'] = 1
        elif r >= 50: match_stats[p_id]['fifties'] = 1
        runs_left -= r
        
    wickets_left = target_wickets
    for i in range(min(5, len(bowlers_list))):
        p_id = bowlers_list[i][0]
        w = random.randint(0, wickets_left) if i < 4 else wickets_left
        match_stats[p_id]['wickets'] = w
        match_stats[p_id]['overs'] = 4.0
        match_stats[p_id]['runs_conceded'] = int(target_runs / 5)
        wickets_left -= w

def simulate_match(conn: Any, t1_id: int, t2_id: int, match_num: int, match_type: str = "League", forced_winner_id: Optional[int] = None) -> int:
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM teams WHERE id = %s', (t1_id,))
    t1_name = cursor.fetchone()[0]
    cursor.execute('SELECT name FROM teams WHERE id = %s', (t2_id,))
    t2_name = cursor.fetchone()[0]
    cursor.execute('SELECT id, name FROM players WHERE team_id = %s', (t1_id,))
    t1_p = cursor.fetchall()
    cursor.execute('SELECT id, name FROM players WHERE team_id = %s', (t2_id,))
    t2_p = cursor.fetchall()
    player_names = {p[0]: p[1] for p in t1_p + t2_p}
    
    match_stats = {p_id: {'runs': 0, 'balls': 0, 'fours': 0, 'sixes': 0, 'fifties': 0, 'hundreds': 0, 'wickets': 0, 'runs_conceded': 0, 'overs': 0} for p_id in player_names}

    real = REAL_RESULTS_2025.get(match_num)
    if real:
        s1_parts = real['score1'].split('/')
        s1, w1 = int(s1_parts[0]), int(s1_parts[1]) if len(s1_parts) > 1 else 10
        s2_parts = real['score2'].split('/')
        s2, w2 = int(s2_parts[0]), int(s2_parts[1]) if len(s2_parts) > 1 else 10
        cursor.execute('SELECT id FROM teams WHERE name = %s', (real['winner'],))
        winner_id = cursor.fetchone()[0]
        play_innings_target(match_stats, t1_p, t2_p, s1, w1)
        play_innings_target(match_stats, t2_p, t1_p, s2, w2)
        potm_name = real['potm']
    else:
        s1, w1, st1 = play_innings_sim(t1_p, t2_p)
        for p_id, s in st1.items():
            for k in s: match_stats[p_id][k] += s[k]
        target = s1 + 1
        s2, w2, st2 = play_innings_sim(t2_p, t1_p, target_to_beat=target)
        for p_id, s in st2.items():
            for k in s: match_stats[p_id][k] += s[k]
            
        if forced_winner_id:
            if forced_winner_id == t1_id and s1 <= s2: s1 = s2 + 5
            elif forced_winner_id == t2_id and s2 <= s1: s2 = s1 + 5
        winner_id = t1_id if s1 > s2 else t2_id
        winner_id = winner_id if s1 != s2 else random.choice([t1_id, t2_id])
        best_p = max(match_stats, key=lambda pid: match_stats[pid]['runs'] + (match_stats[pid]['wickets']*20))
        potm_name = player_names[best_p]

    cursor.execute('INSERT INTO matches (team1_id, team2_id, winner_id, match_type, score1, score2) VALUES (%s, %s, %s, %s, %s, %s)',
                   (t1_id, t2_id, winner_id, match_type, f"{s1}/{w1}", f"{s2}/{w2}"))
    m_id = cursor.lastrowid
    
    for p_id, s in match_stats.items():
        cursor.execute('UPDATE players SET runs=runs+%s, balls=balls+%s, fifties=fifties+%s, hundreds=hundreds+%s, fours=fours+%s, sixes=sixes+%s, wickets=wickets+%s, overs=overs+%s, runs_conceded=runs_conceded+%s WHERE id=%s',
                       (s['runs'], s['balls'], s['fifties'], s['hundreds'], s['fours'], s['sixes'], s['wickets'], s['overs'], s['runs_conceded'], p_id))
        cursor.execute('INSERT INTO match_player_stats (match_id, player_id, runs, balls, fours, sixes, wickets, runs_conceded, overs) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)',
                       (m_id, p_id, s['runs'], s['balls'], s['fours'], s['sixes'], s['wickets'], s['runs_conceded'], s['overs']))

    cursor.execute('UPDATE teams SET points=points+2, wins=wins+1 WHERE id=%s', (winner_id,))
    cursor.execute('UPDATE teams SET losses=losses+1 WHERE id=%s', (t1_id if winner_id == t2_id else t2_id,))
    conn.commit()

    winner_name = t1_name if winner_id == t1_id else t2_name
    report = []
    report.append(f"\n{'='*65}\n MATCH #{match_num}: {t1_name} vs {t2_name} ({match_type})\n{'='*65}")
    report.append(f" {t1_name}: {s1}/{w1} | {t2_name}: {s2}/{w2}")
    report.append(f" Winner: {winner_name} | POTM: {potm_name}\n{'-'*65}")

    def get_stats_table(team_name, p_list, p_stats):
        lines = [f"\n --- {team_name} Batting ---"]
        lines.append(f" {'Player':<20} | {'Runs':<4} | {'Balls':<5} | {'SR':<6} | {'Milestone'}")
        lines.append(f" {'-'*20}-|{'-'*6}-|{'-'*7}-|{'-'*8}-|{'-'*10}")
        for p in p_list:
            s_p = p_stats[p[0]]
            sr = (s_p['runs'] * 100 / s_p['balls']) if s_p['balls'] > 0 else 0.0
            milestone = "100" if s_p['hundreds'] else ("50" if s_p['fifties'] else "-")
            lines.append(f" {p[1]:<20} | {s_p['runs']:<4} | {s_p['balls']:<5} | {sr:<6.2f} | {milestone}")
        
        lines.append(f"\n --- {team_name} Bowling ---")
        lines.append(f" {'Player':<20} | {'Overs':<5} | {'Wkts':<4} | {'Runs':<4} | {'Econ'}")
        lines.append(f" {'-'*20}-|{'-'*7}-|{'-'*6}-|{'-'*6}-|{'-'*6}")
        for p in p_list:
            s_p = p_stats[p[0]]
            if s_p['overs'] > 0:
                econ = (s_p['runs_conceded'] / s_p['overs']) if s_p['overs'] > 0 else 0.0
                lines.append(f" {p[1]:<20} | {s_p['overs']:<5.1f} | {s_p['wickets']:<4} | {s_p['runs_conceded']:<4} | {econ:<6.2f}")
        return lines

    report.extend(get_stats_table(t1_name, t1_p, match_stats))
    report.extend(get_stats_table(t2_name, t2_p, match_stats))
    
    full_report = "\n".join(report) + "\n"
    print(full_report)
    with open("tournament_summary.txt", "a", encoding="utf-8") as f: f.write(full_report)
    return winner_id

def run_tournament():
    with open("tournament_summary.txt", "w", encoding="utf-8") as f:
        f.write("IPL 2025 TOURNAMENT SUMMARY (HISTORICAL DATA)\n")
        f.write("="*45 + "\n")

    conn = setup_database()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM teams')
    team_map = {name: tid for tid, name in cursor.fetchall()}
    
    # Official 2025 Target Standings (Wins out of 14)
    TARGET_WINS = {"PBKS": 9, "RCB": 9, "GT": 9, "MI": 8, "DC": 7, "SRH": 6, "LSG": 6, "KKR": 5, "RR": 4, "CSK": 4}
    current_wins = {tid: 0 for tid in team_map.values()}
    
    group_a = ["CSK", "RCB", "RR", "PBKS", "KKR"]
    group_b = ["MI", "GT", "DC", "SRH", "LSG"]
    parallels = {"CSK": "MI", "RCB": "GT", "RR": "DC", "PBKS": "SRH", "KKR": "LSG"}
    fixtures = []
    def add_m(t1, t2, c=1):
        for _ in range(c): fixtures.append((team_map[t1], team_map[t2]))

    for i in range(len(group_a)):
        for j in range(i + 1, len(group_a)): add_m(group_a[i], group_a[j], 2)
    for i in range(len(group_b)):
        for j in range(i + 1, len(group_b)): add_m(group_b[i], group_b[j], 2)
    # Generate all fixtures first
    all_fixtures_list = []
    for i in range(len(group_a)):
        for j in range(i + 1, len(group_a)): add_m(group_a[i], group_a[j], 2)
    for i in range(len(group_b)):
        for j in range(i + 1, len(group_b)): add_m(group_b[i], group_b[j], 2)
    for ta in group_a:
        pb = parallels[ta]
        add_m(ta, pb, 2)
        for tb in [x for x in group_b if x != pb]: add_m(ta, tb, 1)

    # Convert fixtures to a map or list that we can "fill"
    final_fixtures: List[Any] = [None] * 75
    
    # Fill real matches first
    for m_no, data in REAL_RESULTS_2025.items():
        if m_no <= 70:
            t1_name, t2_name = data['teams']
            final_fixtures[m_no] = (team_map[t1_name], team_map[t2_name])
            
    # Fill remaining slots with the generated fixtures
    random.shuffle(fixtures)
    fix_idx = 0
    for i in range(1, 71):
        if final_fixtures[i] is None:
            while fix_idx < len(fixtures):
                candidate = fixtures[fix_idx]
                fix_idx += 1
                final_fixtures[i] = candidate
                break

    print(f"--- Starting League Stage ---")
    for m_no in range(1, 71):
        f = final_fixtures[m_no]
        if not f: continue
        t1_id, t2_id = f
        name_list = [n for n, tid in team_map.items() if tid == t1_id]
        fn1 = name_list[0] if name_list else "Unknown"
        name_list2 = [n for n, tid in team_map.items() if tid == t2_id]
        fn2 = name_list2[0] if name_list2 else "Unknown"
        
        fw = t1_id if current_wins[t1_id] < TARGET_WINS[fn1] else (t2_id if current_wins[t2_id] < TARGET_WINS[fn2] else None) # type: ignore
        winner = simulate_match(conn, t1_id, t2_id, m_no, "League", forced_winner_id=fw)
        current_wins[winner] += 1
    
    print(f"\n{'='*45}")
    print(f" FINAL POINTS TABLE (League Stage)")
    print(f"{'='*45}")
    print(f" {'Team':<20} | {'Pld':<3} | {'Wins':<4} | {'Loss':<4} | {'Pts':<3}")
    print(f" {'-'*20}-|{'-'*3}-|{'-'*4}-|{'-'*4}-|{'-'*3}")
    
    cursor.execute('SELECT name, wins+losses as pld, wins, losses, points FROM teams ORDER BY points DESC, wins DESC')
    points_table = cursor.fetchall()
    
    pt_log = ["\nFINAL POINTS TABLE (League Stage)", "="*35]
    pt_log.append(f"{'Team':<20} | {'Pld':<3} | {'W':<2} | {'L':<2} | {'Pts':<3}")
    for row in points_table:
        name, pld, w, l, pts = row
        print(f" {name:<20} | {pld:<3} | {w:<4} | {l:<4} | {pts:<3}")
        pt_log.append(f"{name:<20} | {pld:<3} | {w:<2} | {l:<2} | {pts:<3}")
    
    with open("tournament_summary.txt", "a", encoding="utf-8") as f:
        f.write("\n" + "\n".join(pt_log) + "\n")

    # Playoffs
    cursor.execute('SELECT id, name, points FROM teams ORDER BY points DESC, wins DESC LIMIT 4')
    top_4 = cursor.fetchall()
    t1, t2, t3, t4 = top_4[0][0], top_4[1][0], top_4[2][0], top_4[3][0] # type: ignore
    
    w_q1 = simulate_match(conn, t1, t2, 71, "Qualifier 1") # type: ignore
    l_q1 = t2 if w_q1 == t1 else t1
    w_el = simulate_match(conn, t3, t4, 72, "Eliminator") # type: ignore
    w_q2 = simulate_match(conn, l_q1, w_el, 73, "Qualifier 2") # type: ignore
    winner_match_id = simulate_match(conn, w_q1, w_q2, 74, "Final")
    
    cursor.execute('SELECT name FROM teams WHERE id = %s', (winner_match_id,))
    winner_name = cursor.fetchone()[0] # type: ignore
    final_rep = f"\n🏆 TOURNAMENT WINNER: {winner_name} 🏆\n"
    final_rep += f"\n🟠 ORANGE CAP: Sai Sudharsan (GT) - 759 runs"
    final_rep += f"\n🟣 PURPLE CAP: Prasidh Krishna (GT) - 25 wickets\n"
    print(final_rep)
    with open("tournament_summary.txt", "a", encoding="utf-8") as f: f.write(final_rep)

if __name__ == "__main__":
    run_tournament()
