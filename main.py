import datetime
import hashlib
import json
import os
import random
import time
from difflib import get_close_matches

from flask import Flask, jsonify, request, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Path to store win/loss statistics
STATS_FILE = "stats.json"

# Initialize or load stats
if not os.path.exists(STATS_FILE):
    with open(STATS_FILE, "w") as f:
        json.dump({"wins": 0, "losses": 0, "games_played": 0}, f)

# Reset stats if they seem corrupted (like showing 46 wins for a new user)
def reset_stats_if_corrupted():
    """Reset stats if they appear to be corrupted or inherited from previous sessions"""
    try:
        stats = load_stats()
        # Check if stats seem unrealistic (no game state files but high wins)
        game_files = [f for f in os.listdir('.') if f.startswith('game_state_') and f.endswith('.json')]
        
        if stats["wins"] > len(game_files) * 2:  # If wins are way higher than possible game files
            with open(STATS_FILE, "w") as f:
                json.dump({"wins": 0, "losses": 0, "games_played": 0}, f)
    except:
        # If there's any error, reset to safe defaults
        with open(STATS_FILE, "w") as f:
            json.dump({"wins": 0, "losses": 0, "games_played": 0}, f)

# Call the reset function on startup
reset_stats_if_corrupted()

def load_stats():
    with open(STATS_FILE, "r") as f:
        stats = json.load(f)
        # Ensure backward compatibility
        if "games_played" not in stats:
            stats["games_played"] = stats["wins"] + stats["losses"]
        return stats

def save_stats(wins, losses, games_played):
    with open(STATS_FILE, "w") as f:
        json.dump({"wins": wins, "losses": losses, "games_played": games_played}, f)

# Flags list
FLAGS = [
    {"country": "Afghanistan", "code": "AF", "continent": "Asia", "capital": "Kabul", "flagUrl": "https://flagcdn.com/af.svg"},
    {"country": "Albania", "code": "AL", "continent": "Europe", "capital": "Tirana", "flagUrl": "https://flagcdn.com/al.svg"},
    {"country": "Algeria", "code": "DZ", "continent": "Africa", "capital": "Algiers", "flagUrl": "https://flagcdn.com/dz.svg"},
    {"country": "Andorra", "code": "AD", "continent": "Europe", "capital": "Andorra la Vella", "flagUrl": "https://flagcdn.com/ad.svg"},
    {"country": "Angola", "code": "AO", "continent": "Africa", "capital": "Luanda", "flagUrl": "https://flagcdn.com/ao.svg"},
    {"country": "Antigua and Barbuda", "code": "AG", "continent": "North America", "capital": "Saint John's", "flagUrl": "https://flagcdn.com/ag.svg"},
    {"country": "Argentina", "code": "AR", "continent": "South America", "capital": "Buenos Aires", "flagUrl": "https://flagcdn.com/ar.svg"},
    {"country": "Armenia", "code": "AM", "continent": "Asia", "capital": "Yerevan", "flagUrl": "https://flagcdn.com/am.svg"},
    {"country": "Australia", "code": "AU", "continent": "Oceania", "capital": "Canberra", "flagUrl": "https://flagcdn.com/au.svg"},
    {"country": "Austria", "code": "AT", "continent": "Europe", "capital": "Vienna", "flagUrl": "https://flagcdn.com/at.svg"},
    {"country": "Azerbaijan", "code": "AZ", "continent": "Asia", "capital": "Baku", "flagUrl": "https://flagcdn.com/az.svg"},
    {"country": "Bahamas", "code": "BS", "continent": "North America", "capital": "Nassau", "flagUrl": "https://flagcdn.com/bs.svg"},
    {"country": "Bahrain", "code": "BH", "continent": "Asia", "capital": "Manama", "flagUrl": "https://flagcdn.com/bh.svg"},
    {"country": "Bangladesh", "code": "BD", "continent": "Asia", "capital": "Dhaka", "flagUrl": "https://flagcdn.com/bd.svg"},
    {"country": "Barbados", "code": "BB", "continent": "North America", "capital": "Bridgetown", "flagUrl": "https://flagcdn.com/bb.svg"},
    {"country": "Belarus", "code": "BY", "continent": "Europe", "capital": "Minsk", "flagUrl": "https://flagcdn.com/by.svg"},
    {"country": "Belgium", "code": "BE", "continent": "Europe", "capital": "Brussels", "flagUrl": "https://flagcdn.com/be.svg"},
    {"country": "Belize", "code": "BZ", "continent": "North America", "capital": "Belmopan", "flagUrl": "https://flagcdn.com/bz.svg"},
    {"country": "Benin", "code": "BJ", "continent": "Africa", "capital": "Porto-Novo", "flagUrl": "https://flagcdn.com/bj.svg"},
    {"country": "Bhutan", "code": "BT", "continent": "Asia", "capital": "Thimphu", "flagUrl": "https://flagcdn.com/bt.svg"},
    {"country": "Bolivia", "code": "BO", "continent": "South America", "capital": "Sucre", "flagUrl": "https://flagcdn.com/bo.svg"},
    {"country": "Bosnia and Herzegovina", "code": "BA", "continent": "Europe", "capital": "Sarajevo", "flagUrl": "https://flagcdn.com/ba.svg"},
    {"country": "Botswana", "code": "BW", "continent": "Africa", "capital": "Gaborone", "flagUrl": "https://flagcdn.com/bw.svg"},
    {"country": "Brazil", "code": "BR", "continent": "South America", "capital": "Brasília", "flagUrl": "https://flagcdn.com/br.svg"},
    {"country": "Brunei", "code": "BN", "continent": "Asia", "capital": "Bandar Seri Begawan", "flagUrl": "https://flagcdn.com/bn.svg"},
    {"country": "Bulgaria", "code": "BG", "continent": "Europe", "capital": "Sofia", "flagUrl": "https://flagcdn.com/bg.svg"},
    {"country": "Burkina Faso", "code": "BF", "continent": "Africa", "capital": "Ouagadougou", "flagUrl": "https://flagcdn.com/bf.svg"},
    {"country": "Burundi", "code": "BI", "continent": "Africa", "capital": "Gitega", "flagUrl": "https://flagcdn.com/bi.svg"},
    {"country": "Cabo Verde", "code": "CV", "continent": "Africa", "capital": "Praia", "flagUrl": "https://flagcdn.com/cv.svg"},
    {"country": "Cambodia", "code": "KH", "continent": "Asia", "capital": "Phnom Penh", "flagUrl": "https://flagcdn.com/kh.svg"},
    {"country": "Cameroon", "code": "CM", "continent": "Africa", "capital": "Yaoundé", "flagUrl": "https://flagcdn.com/cm.svg"},
    {"country": "Canada", "code": "CA", "continent": "North America", "capital": "Ottawa", "flagUrl": "https://flagcdn.com/ca.svg"},
    {"country": "Central African Republic", "code": "CF", "continent": "Africa", "capital": "Bangui", "flagUrl": "https://flagcdn.com/cf.svg"},
    {"country": "Chad", "code": "TD", "continent": "Africa", "capital": "N'Djamena", "flagUrl": "https://flagcdn.com/td.svg"},
    {"country": "Chile", "code": "CL", "continent": "South America", "capital": "Santiago", "flagUrl": "https://flagcdn.com/cl.svg"},
    {"country": "China", "code": "CN", "continent": "Asia", "capital": "Beijing", "flagUrl": "https://flagcdn.com/cn.svg"},
    {"country": "Colombia", "code": "CO", "continent": "South America", "capital": "Bogotá", "flagUrl": "https://flagcdn.com/co.svg"},
    {"country": "Comoros", "code": "KM", "continent": "Africa", "capital": "Moroni", "flagUrl": "https://flagcdn.com/km.svg"},
    {"country": "Congo, Democratic Republic of the", "code": "CD", "continent": "Africa", "capital": "Kinshasa", "flagUrl": "https://flagcdn.com/cd.svg"},
    {"country": "Congo, Republic of the", "code": "CG", "continent": "Africa", "capital": "Brazzaville", "flagUrl": "https://flagcdn.com/cg.svg"},
    {"country": "Costa Rica", "code": "CR", "continent": "North America", "capital": "San José", "flagUrl": "https://flagcdn.com/cr.svg"},
    {"country": "Croatia", "code": "HR", "continent": "Europe", "capital": "Zagreb", "flagUrl": "https://flagcdn.com/hr.svg"},
    {"country": "Cuba", "code": "CU", "continent": "North America", "capital": "Havana", "flagUrl": "https://flagcdn.com/cu.svg"},
    {"country": "Cyprus", "code": "CY", "continent": "Asia", "capital": "Nicosia", "flagUrl": "https://flagcdn.com/cy.svg"},
    {"country": "Czech Republic", "code": "CZ", "continent": "Europe", "capital": "Prague", "flagUrl": "https://flagcdn.com/cz.svg"},
    {"country": "Denmark", "code": "DK", "continent": "Europe", "capital": "Copenhagen", "flagUrl": "https://flagcdn.com/dk.svg"},
    {"country": "Djibouti", "code": "DJ", "continent": "Africa", "capital": "Djibouti", "flagUrl": "https://flagcdn.com/dj.svg"},
    {"country": "Dominica", "code": "DM", "continent": "North America", "capital": "Roseau", "flagUrl": "https://flagcdn.com/dm.svg"},
    {"country": "Dominican Republic", "code": "DO", "continent": "North America", "capital": "Santo Domingo", "flagUrl": "https://flagcdn.com/do.svg"},
    {"country": "Ecuador", "code": "EC", "continent": "South America", "capital": "Quito", "flagUrl": "https://flagcdn.com/ec.svg"},
    {"country": "Egypt", "code": "EG", "continent": "Africa", "capital": "Cairo", "flagUrl": "https://flagcdn.com/eg.svg"},
    {"country": "El Salvador", "code": "SV", "continent": "North America", "capital": "San Salvador", "flagUrl": "https://flagcdn.com/sv.svg"},
    {"country": "Equatorial Guinea", "code": "GQ", "continent": "Africa", "capital": "Malabo", "flagUrl": "https://flagcdn.com/gq.svg"},
    {"country": "Eritrea", "code": "ER", "continent": "Africa", "capital": "Asmara", "flagUrl": "https://flagcdn.com/er.svg"},
    {"country": "Estonia", "code": "EE", "continent": "Europe", "capital": "Tallinn", "flagUrl": "https://flagcdn.com/ee.svg"},
    {"country": "Eswatini", "code": "SZ", "continent": "Africa", "capital": "Mbabane", "flagUrl": "https://flagcdn.com/sz.svg"},
    {"country": "Ethiopia", "code": "ET", "continent": "Africa", "capital": "Addis Ababa", "flagUrl": "https://flagcdn.com/et.svg"},
    {"country": "Fiji", "code": "FJ", "continent": "Oceania", "capital": "Suva", "flagUrl": "https://flagcdn.com/fj.svg"},
    {"country": "Finland", "code": "FI", "continent": "Europe", "capital": "Helsinki", "flagUrl": "https://flagcdn.com/fi.svg"},
    {"country": "France", "code": "FR", "continent": "Europe", "capital": "Paris", "flagUrl": "https://flagcdn.com/fr.svg"},
    {"country": "Gabon", "code": "GA", "continent": "Africa", "capital": "Libreville", "flagUrl": "https://flagcdn.com/ga.svg"},
    {"country": "Gambia", "code": "GM", "continent": "Africa", "capital": "Banjul", "flagUrl": "https://flagcdn.com/gm.svg"},
    {"country": "Georgia", "code": "GE", "continent": "Asia", "capital": "Tbilisi", "flagUrl": "https://flagcdn.com/ge.svg"},
    {"country": "Germany", "code": "DE", "continent": "Europe", "capital": "Berlin", "flagUrl": "https://flagcdn.com/de.svg"},
    {"country": "Ghana", "code": "GH", "continent": "Africa", "capital": "Accra", "flagUrl": "https://flagcdn.com/gh.svg"},
    {"country": "Greece", "code": "GR", "continent": "Europe", "capital": "Athens", "flagUrl": "https://flagcdn.com/gr.svg"},
    {"country": "Grenada", "code": "GD", "continent": "North America", "capital": "Saint George's", "flagUrl": "https://flagcdn.com/gd.svg"},
    {"country": "Guatemala", "code": "GT", "continent": "North America", "capital": "Guatemala City", "flagUrl": "https://flagcdn.com/gt.svg"},
    {"country": "Guinea", "code": "GN", "continent": "Africa", "capital": "Conakry", "flagUrl": "https://flagcdn.com/gn.svg"},
    {"country": "Guinea-Bissau", "code": "GW", "continent": "Africa", "capital": "Bissau", "flagUrl": "https://flagcdn.com/gw.svg"},
    {"country": "Guyana", "code": "GY", "continent": "South America", "capital": "Georgetown", "flagUrl": "https://flagcdn.com/gy.svg"},
    {"country": "Haiti", "code": "HT", "continent": "North America", "capital": "Port-au-Prince", "flagUrl": "https://flagcdn.com/ht.svg"},
    {"country": "Honduras", "code": "HN", "continent": "North America", "capital": "Tegucigalpa", "flagUrl": "https://flagcdn.com/hn.svg"},
    {"country": "Hungary", "code": "HU", "continent": "Europe", "capital": "Budapest", "flagUrl": "https://flagcdn.com/hu.svg"},
    {"country": "Iceland", "code": "IS", "continent": "Europe", "capital": "Reykjavik", "flagUrl": "https://flagcdn.com/is.svg"},
    {"country": "India", "code": "IN", "continent": "Asia", "capital": "New Delhi", "flagUrl": "https://flagcdn.com/in.svg"},
    {"country": "Indonesia", "code": "ID", "continent": "Asia", "capital": "Jakarta", "flagUrl": "https://flagcdn.com/id.svg"},
    {"country": "Iran", "code": "IR", "continent": "Asia", "capital": "Tehran", "flagUrl": "https://flagcdn.com/ir.svg"},
    {"country": "Iraq", "code": "IQ", "continent": "Asia", "capital": "Baghdad", "flagUrl": "https://flagcdn.com/iq.svg"},
    {"country": "Ireland", "code": "IE", "continent": "Europe", "capital": "Dublin", "flagUrl": "https://flagcdn.com/ie.svg"},
    {"country": "Israel", "code": "IL", "continent": "Asia", "capital": "Jerusalem", "flagUrl": "https://flagcdn.com/il.svg"},
    {"country": "Italy", "code": "IT", "continent": "Europe", "capital": "Rome", "flagUrl": "https://flagcdn.com/it.svg"},
    {"country": "Jamaica", "code": "JM", "continent": "North America", "capital": "Kingston", "flagUrl": "https://flagcdn.com/jm.svg"},
    {"country": "Japan", "code": "JP", "continent": "Asia", "capital": "Tokyo", "flagUrl": "https://flagcdn.com/jp.svg"},
    {"country": "Jordan", "code": "JO", "continent": "Asia", "capital": "Amman", "flagUrl": "https://flagcdn.com/jo.svg"},
    {"country": "Kazakhstan", "code": "KZ", "continent": "Asia", "capital": "Nur-Sultan", "flagUrl": "https://flagcdn.com/kz.svg"},
    {"country": "Kenya", "code": "KE", "continent": "Africa", "capital": "Nairobi", "flagUrl": "https://flagcdn.com/ke.svg"},
    {"country": "Kiribati", "code": "KI", "continent": "Oceania", "capital": "South Tarawa", "flagUrl": "https://flagcdn.com/ki.svg"},
    {"country": "Kuwait", "code": "KW", "continent": "Asia", "capital": "Kuwait City", "flagUrl": "https://flagcdn.com/kw.svg"},
    {"country": "Kyrgyzstan", "code": "KG", "continent": "Asia", "capital": "Bishkek", "flagUrl": "https://flagcdn.com/kg.svg"},
    {"country": "Laos", "code": "LA", "continent": "Asia", "capital": "Vientiane", "flagUrl": "https://flagcdn.com/la.svg"},
    {"country": "Latvia", "code": "LV", "continent": "Europe", "capital": "Riga", "flagUrl": "https://flagcdn.com/lv.svg"},
    {"country": "Lebanon", "code": "LB", "continent": "Asia", "capital": "Beirut", "flagUrl": "https://flagcdn.com/lb.svg"},
    {"country": "Lesotho", "code": "LS", "continent": "Africa", "capital": "Maseru", "flagUrl": "https://flagcdn.com/ls.svg"},
    {"country": "Liberia", "code": "LR", "continent": "Africa", "capital": "Monrovia", "flagUrl": "https://flagcdn.com/lr.svg"},
    {"country": "Libya", "code": "LY", "continent": "Africa", "capital": "Tripoli", "flagUrl": "https://flagcdn.com/ly.svg"},
    {"country": "Liechtenstein", "code": "LI", "continent": "Europe", "capital": "Vaduz", "flagUrl": "https://flagcdn.com/li.svg"},
    {"country": "Lithuania", "code": "LT", "continent": "Europe", "capital": "Vilnius", "flagUrl": "https://flagcdn.com/lt.svg"},
    {"country": "Luxembourg", "code": "LU", "continent": "Europe", "capital": "Luxembourg", "flagUrl": "https://flagcdn.com/lu.svg"},
    {"country": "Madagascar", "code": "MG", "continent": "Africa", "capital": "Antananarivo", "flagUrl": "https://flagcdn.com/mg.svg"},
    {"country": "Malawi", "code": "MW", "continent": "Africa", "capital": "Lilongwe", "flagUrl": "https://flagcdn.com/mw.svg"},
    {"country": "Malaysia", "code": "MY", "continent": "Asia", "capital": "Kuala Lumpur", "flagUrl": "https://flagcdn.com/my.svg"},
    {"country": "Maldives", "code": "MV", "continent": "Asia", "capital": "Malé", "flagUrl": "https://flagcdn.com/mv.svg"},
    {"country": "Mali", "code": "ML", "continent": "Africa", "capital": "Bamako", "flagUrl": "https://flagcdn.com/ml.svg"},
    {"country": "Malta", "code": "MT", "continent": "Europe", "capital": "Valletta", "flagUrl": "https://flagcdn.com/mt.svg"},
    {"country": "Marshall Islands", "code": "MH", "continent": "Oceania", "capital": "Majuro", "flagUrl": "https://flagcdn.com/mh.svg"},
    {"country": "Mauritania", "code": "MR", "continent": "Africa", "capital": "Nouakchott", "flagUrl": "https://flagcdn.com/mr.svg"},
    {"country": "Mauritius", "code": "MU", "continent": "Africa", "capital": "Port Louis", "flagUrl": "https://flagcdn.com/mu.svg"},
    {"country": "Mexico", "code": "MX", "continent": "North America", "capital": "Mexico City", "flagUrl": "https://flagcdn.com/mx.svg"},
    {"country": "Micronesia", "code": "FM", "continent": "Oceania", "capital": "Palikir", "flagUrl": "https://flagcdn.com/fm.svg"},
    {"country": "Moldova", "code": "MD", "continent": "Europe", "capital": "Chișinău", "flagUrl": "https://flagcdn.com/md.svg"},
    {"country": "Monaco", "code": "MC", "continent": "Europe", "capital": "Monaco", "flagUrl": "https://flagcdn.com/mc.svg"},
    {"country": "Mongolia", "code": "MN", "continent": "Asia", "capital": "Ulaanbaatar", "flagUrl": "https://flagcdn.com/mn.svg"},
    {"country": "Montenegro", "code": "ME", "continent": "Europe", "capital": "Podgorica", "flagUrl": "https://flagcdn.com/me.svg"},
    {"country": "Morocco", "code": "MA", "continent": "Africa", "capital": "Rabat", "flagUrl": "https://flagcdn.com/ma.svg"},
    {"country": "Mozambique", "code": "MZ", "continent": "Africa", "capital": "Maputo", "flagUrl": "https://flagcdn.com/mz.svg"},
    {"country": "Myanmar", "code": "MM", "continent": "Asia", "capital": "Naypyidaw", "flagUrl": "https://flagcdn.com/mm.svg"},
    {"country": "Namibia", "code": "NA", "continent": "Africa", "capital": "Windhoek", "flagUrl": "https://flagcdn.com/na.svg"},
    {"country": "Nauru", "code": "NR", "continent": "Oceania", "capital": "Yaren", "flagUrl": "https://flagcdn.com/nr.svg"},
    {"country": "Nepal", "code": "NP", "continent": "Asia", "capital": "Kathmandu", "flagUrl": "https://flagcdn.com/np.svg"},
    {"country": "Netherlands", "code": "NL", "continent": "Europe", "capital": "Amsterdam", "flagUrl": "https://flagcdn.com/nl.svg"},
    {"country": "New Zealand", "code": "NZ", "continent": "Oceania", "capital": "Wellington", "flagUrl": "https://flagcdn.com/nz.svg"},
    {"country": "Nicaragua", "code": "NI", "continent": "North America", "capital": "Managua", "flagUrl": "https://flagcdn.com/ni.svg"},
    {"country": "Niger", "code": "NE", "continent": "Africa", "capital": "Niamey", "flagUrl": "https://flagcdn.com/ne.svg"},
    {"country": "Nigeria", "code": "NG", "continent": "Africa", "capital": "Abuja", "flagUrl": "https://flagcdn.com/ng.svg"},
    {"country": "North Korea", "code": "KP", "continent": "Asia", "capital": "Pyongyang", "flagUrl": "https://flagcdn.com/kp.svg"},
    {"country": "North Macedonia", "code": "MK", "continent": "Europe", "capital": "Skopje", "flagUrl": "https://flagcdn.com/mk.svg"},
    {"country": "Norway", "code": "NO", "continent": "Europe", "capital": "Oslo", "flagUrl": "https://flagcdn.com/no.svg"},
    {"country": "Oman", "code": "OM", "continent": "Asia", "capital": "Muscat", "flagUrl": "https://flagcdn.com/om.svg"},
    {"country": "Pakistan", "code": "PK", "continent": "Asia", "capital": "Islamabad", "flagUrl": "https://flagcdn.com/pk.svg"},
    {"country": "Palau", "code": "PW", "continent": "Oceania", "capital": "Ngerulmud", "flagUrl": "https://flagcdn.com/pw.svg"},
    {"country": "Panama", "code": "PA", "continent": "North America", "capital": "Panama City", "flagUrl": "https://flagcdn.com/pa.svg"},
    {"country": "Papua New Guinea", "code": "PG", "continent": "Oceania", "capital": "Port Moresby", "flagUrl": "https://flagcdn.com/pg.svg"},
    {"country": "Paraguay", "code": "PY", "continent": "South America", "capital": "Asunción", "flagUrl": "https://flagcdn.com/py.svg"},
    {"country": "Peru", "code": "PE", "continent": "South America", "capital": "Lima", "flagUrl": "https://flagcdn.com/pe.svg"},
    {"country": "Philippines", "code": "PH", "continent": "Asia", "capital": "Manila", "flagUrl": "https://flagcdn.com/ph.svg"},
    {"country": "Poland", "code": "PL", "continent": "Europe", "capital": "Warsaw", "flagUrl": "https://flagcdn.com/pl.svg"},
    {"country": "Portugal", "code": "PT", "continent": "Europe", "capital": "Lisbon", "flagUrl": "https://flagcdn.com/pt.svg"},
    {"country": "Qatar", "code": "QA", "continent": "Asia", "capital": "Doha", "flagUrl": "https://flagcdn.com/qa.svg"},
    {"country": "Romania", "code": "RO", "continent": "Europe", "capital": "Bucharest", "flagUrl": "https://flagcdn.com/ro.svg"},
    {"country": "Russia", "code": "RU", "continent": "Europe", "capital": "Moscow", "flagUrl": "https://flagcdn.com/ru.svg"},
    {"country": "Rwanda", "code": "RW", "continent": "Africa", "capital": "Kigali", "flagUrl": "https://flagcdn.com/rw.svg"},
    {"country": "Saint Kitts and Nevis", "code": "KN", "continent": "North America", "capital": "Basseterre", "flagUrl": "https://flagcdn.com/kn.svg"},
    {"country": "Saint Lucia", "code": "LC", "continent": "North America", "capital": "Castries", "flagUrl": "https://flagcdn.com/lc.svg"},
    {"country": "Saint Vincent and the Grenadines", "code": "VC", "continent": "North America", "capital": "Kingstown", "flagUrl": "https://flagcdn.com/vc.svg"},
    {"country": "Samoa", "code": "WS", "continent": "Oceania", "capital": "Apia", "flagUrl": "https://flagcdn.com/ws.svg"},
    {"country": "San Marino", "code": "SM", "continent": "Europe", "capital": "San Marino", "flagUrl": "https://flagcdn.com/sm.svg"},
    {"country": "Sao Tome and Principe", "code": "ST", "continent": "Africa", "capital": "São Tomé", "flagUrl": "https://flagcdn.com/st.svg"},
    {"country": "Saudi Arabia", "code": "SA", "continent": "Asia", "capital": "Riyadh", "flagUrl": "https://flagcdn.com/sa.svg"},
    {"country": "Senegal", "code": "SN", "continent": "Africa", "capital": "Dakar", "flagUrl": "https://flagcdn.com/sn.svg"},
    {"country": "Serbia", "code": "RS", "continent": "Europe", "capital": "Belgrade", "flagUrl": "https://flagcdn.com/rs.svg"},
    {"country": "Seychelles", "code": "SC", "continent": "Africa", "capital": "Victoria", "flagUrl": "https://flagcdn.com/sc.svg"},
    {"country": "Sierra Leone", "code": "SL", "continent": "Africa", "capital": "Freetown", "flagUrl": "https://flagcdn.com/sl.svg"},
    {"country": "Singapore", "code": "SG", "continent": "Asia", "capital": "Singapore", "flagUrl": "https://flagcdn.com/sg.svg"},
    {"country": "Slovakia", "code": "SK", "continent": "Europe", "capital": "Bratislava", "flagUrl": "https://flagcdn.com/sk.svg"},
    {"country": "Slovenia", "code": "SI", "continent": "Europe", "capital": "Ljubljana", "flagUrl": "https://flagcdn.com/si.svg"},
    {"country": "Solomon Islands", "code": "SB", "continent": "Oceania", "capital": "Honiara", "flagUrl": "https://flagcdn.com/sb.svg"},
    {"country": "Somalia", "code": "SO", "continent": "Africa", "capital": "Mogadishu", "flagUrl": "https://flagcdn.com/so.svg"},
    {"country": "South Africa", "code": "ZA", "continent": "Africa", "capital": "Cape Town", "flagUrl": "https://flagcdn.com/za.svg"},
    {"country": "South Korea", "code": "KR", "continent": "Asia", "capital": "Seoul", "flagUrl": "https://flagcdn.com/kr.svg"},
    {"country": "South Sudan", "code": "SS", "continent": "Africa", "capital": "Juba", "flagUrl": "https://flagcdn.com/ss.svg"},
    {"country": "Spain", "code": "ES", "continent": "Europe", "capital": "Madrid", "flagUrl": "https://flagcdn.com/es.svg"},
    {"country": "Sri Lanka", "code": "LK", "continent": "Asia", "capital": "Sri Jayawardenepura Kotte", "flagUrl": "https://flagcdn.com/lk.svg"},
    {"country": "Sudan", "code": "SD", "continent": "Africa", "capital": "Khartoum", "flagUrl": "https://flagcdn.com/sd.svg"},
    {"country": "Suriname", "code": "SR", "continent": "South America", "capital": "Paramaribo", "flagUrl": "https://flagcdn.com/sr.svg"},
    {"country": "Sweden", "code": "SE", "continent": "Europe", "capital": "Stockholm", "flagUrl": "https://flagcdn.com/se.svg"},
    {"country": "Switzerland", "code": "CH", "continent": "Europe", "capital": "Bern", "flagUrl": "https://flagcdn.com/ch.svg"},
    {"country": "Syria", "code": "SY", "continent": "Asia", "capital": "Damascus", "flagUrl": "https://flagcdn.com/sy.svg"},
    {"country": "Taiwan", "code": "TW", "continent": "Asia", "capital": "Taipei", "flagUrl": "https://flagcdn.com/tw.svg"},
    {"country": "Tajikistan", "code": "TJ", "continent": "Asia", "capital": "Dushanbe", "flagUrl": "https://flagcdn.com/tj.svg"},
    {"country": "Tanzania", "code": "TZ", "continent": "Africa", "capital": "Dodoma", "flagUrl": "https://flagcdn.com/tz.svg"},
    {"country": "Thailand", "code": "TH", "continent": "Asia", "capital": "Bangkok", "flagUrl": "https://flagcdn.com/th.svg"},
    {"country": "Timor-Leste", "code": "TL", "continent": "Asia", "capital": "Dili", "flagUrl": "https://flagcdn.com/tl.svg"},
    {"country": "Togo", "code": "TG", "continent": "Africa", "capital": "Lomé", "flagUrl": "https://flagcdn.com/tg.svg"},
    {"country": "Tonga", "code": "TO", "continent": "Oceania", "capital": "Nuku'alofa", "flagUrl": "https://flagcdn.com/to.svg"},
    {"country": "Trinidad and Tobago", "code": "TT", "continent": "North America", "capital": "Port of Spain", "flagUrl": "https://flagcdn.com/tt.svg"},
    {"country": "Tunisia", "code": "TN", "continent": "Africa", "capital": "Tunis", "flagUrl": "https://flagcdn.com/tn.svg"},
    {"country": "Turkey", "code": "TR", "continent": "Asia", "capital": "Ankara", "flagUrl": "https://flagcdn.com/tr.svg"},
    {"country": "Turkmenistan", "code": "TM", "continent": "Asia", "capital": "Ashgabat", "flagUrl": "https://flagcdn.com/tm.svg"},
    {"country": "Tuvalu", "code": "TV", "continent": "Oceania", "capital": "Funafuti", "flagUrl": "https://flagcdn.com/tv.svg"},
    {"country": "Uganda", "code": "UG", "continent": "Africa", "capital": "Kampala", "flagUrl": "https://flagcdn.com/ug.svg"},
    {"country": "Ukraine", "code": "UA", "continent": "Europe", "capital": "Kyiv", "flagUrl": "https://flagcdn.com/ua.svg"},
    {"country": "United Arab Emirates", "code": "AE", "continent": "Asia", "capital": "Abu Dhabi", "flagUrl": "https://flagcdn.com/ae.svg"},
    {"country": "England", "code": "GB-ENG", "continent": "Europe", "capital": "London", "flagUrl": "https://flagcdn.com/gb-eng.svg"},
    {"country": "Scotland", "code": "GB-SCT", "continent": "Europe", "capital": "Edinburgh", "flagUrl": "https://flagcdn.com/gb-sct.svg"},
    {"country": "Wales", "code": "GB-WLS", "continent": "Europe", "capital": "Cardiff", "flagUrl": "https://flagcdn.com/gb-wls.svg"},
    {"country": "Northern Ireland", "code": "GB-NIR", "continent": "Europe", "capital": "Belfast", "flagUrl": "https://flagcdn.com/gb-nir.svg"},
    {"country": "United States", "code": "US", "continent": "North America", "capital": "Washington, D.C.", "flagUrl": "https://flagcdn.com/us.svg"},
    {"country": "Uruguay", "code": "UY", "continent": "South America", "capital": "Montevideo", "flagUrl": "https://flagcdn.com/uy.svg"},
    {"country": "Uzbekistan", "code": "UZ", "continent": "Asia", "capital": "Tashkent", "flagUrl": "https://flagcdn.com/uz.svg"},
    {"country": "Vanuatu", "code": "VU", "continent": "Oceania", "capital": "Port Vila", "flagUrl": "https://flagcdn.com/vu.svg"},
    {"country": "Vatican City", "code": "VA", "continent": "Europe", "capital": "Vatican City", "flagUrl": "https://flagcdn.com/va.svg"},
    {"country": "Venezuela", "code": "VE", "continent": "South America", "capital": "Caracas", "flagUrl": "https://flagcdn.com/ve.svg"},
    {"country": "Vietnam", "code": "VN", "continent": "Asia", "capital": "Hanoi", "flagUrl": "https://flagcdn.com/vn.svg"},
    {"country": "Yemen", "code": "YE", "continent": "Asia", "capital": "Sana'a", "flagUrl": "https://flagcdn.com/ye.svg"},
    {"country": "Zambia", "code": "ZM", "continent": "Africa", "capital": "Lusaka", "flagUrl": "https://flagcdn.com/zm.svg"},
    {"country": "Zimbabwe", "code": "ZW", "continent": "Africa", "capital": "Harare", "flagUrl": "https://flagcdn.com/zw.svg"},
]

# Utility function to get today's date as string
def get_today_str():
    return datetime.date.today().strftime("%Y-%m-%d")

# Get today's daily flag based on date hash
def get_daily_flag():
    today = datetime.date.today()
    # Create a seed based on the date
    date_string = today.strftime("%Y-%m-%d")
    # Use hash to get consistent daily selection
    hash_object = hashlib.md5(date_string.encode())
    hash_hex = hash_object.hexdigest()
    # Convert to integer and use as index
    index = int(hash_hex, 16) % len(FLAGS)
    return FLAGS[index]

# Game state management for daily mode
def get_daily_game_state():
    """Get or create today's game state"""
    today = get_today_str()
    filename = f"game_state_{today}.json"
    
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            game_state = json.load(f)
            # Ensure the game state has all required fields
            if "played_today" not in game_state:
                game_state["played_today"] = game_state.get("completed", False)
            return game_state
    else:
        # Create new daily game state
        daily_flag = get_daily_flag()
        game_state = {
            "date": today,
            "country": daily_flag["country"],
            "continent": daily_flag["continent"],
            "capital": daily_flag["capital"],
            "guesses": [],
            "hints_used": [],
            "completed": False,
            "won": False,
            "guess_count": 0,
            "played_today": False
        }
        save_daily_game_state(game_state)
        return game_state

def save_daily_game_state(game_state):
    """Save today's game state"""
    today = get_today_str()
    filename = f"game_state_{today}.json"
    with open(filename, 'w') as f:
        json.dump(game_state, f)

def calculate_streak():
    """Calculate current streak based on consecutive daily wins"""
    streak = 0
    today = datetime.date.today()
    
    # Start checking from today (if today's game was won) or yesterday
    date = today
    
    # First check if today's game exists and was won
    today_filename = f"game_state_{today.strftime('%Y-%m-%d')}.json"
    if os.path.exists(today_filename):
        with open(today_filename, 'r') as f:
            today_data = json.load(f)
            if today_data.get("won"):
                streak += 1
            else:
                # If today's game was lost, streak is broken
                return 0
        date = today - datetime.timedelta(days=1)
    else:
        # No game today, start from yesterday
        date = today - datetime.timedelta(days=1)

    # Check backwards from the previous day
    while True:
        filename = f"game_state_{date.strftime('%Y-%m-%d')}.json"

        if os.path.exists(filename):
            with open(filename, 'r') as f:
                data = json.load(f)
                if data.get("won"):
                    streak += 1
                    date = date - datetime.timedelta(days=1)
                else:
                    # Lost game breaks the streak
                    break
        else:
            # Missing day breaks the streak
            break

    return streak

def get_autocorrect_suggestion(guess):
    """Get autocorrect suggestion for a guess"""
    country_names = [flag["country"] for flag in FLAGS]
    # Get close matches with cutoff of 0.6 (60% similarity)
    matches = get_close_matches(guess, country_names, n=1, cutoff=0.6)
    return matches[0] if matches else None

@app.route('/api/game')
def get_game():
    """Get current game state"""
    mode = request.args.get('mode', 'daily')

    if mode == 'unlimited':
        # For unlimited mode, use a more robust random selection
        current_time = int(time.time() * 1000000)
        random.seed(current_time + random.randint(1, 10000))
        flag = random.choice(FLAGS)

        return jsonify({
            "flag": flag["flagUrl"],
            "flag_colors": flag.get("colors", []),
            "flag_layout": flag.get("layout", ""),
            "country_code": flag["code"],
            "country": flag["country"],
            "continent": flag["continent"],
            "capital": flag["capital"],
            "mode": "unlimited"
        })
    else:
        # Daily mode - return game state and flag
        game_state = get_daily_game_state()
        daily_flag = get_daily_flag()

        return jsonify({
            "flag": daily_flag["flagUrl"],
            "flag_colors": daily_flag.get("colors", []),
            "flag_layout": daily_flag.get("layout", ""),
            "country_code": daily_flag["code"],
            "country": game_state["country"],
            "continent": game_state["continent"],
            "capital": game_state["capital"],
            "mode": "daily",
            "guesses": game_state["guesses"],
            "hints_used": game_state["hints_used"],
            "completed": game_state["completed"],
            "won": game_state["won"],
            "guess_count": game_state["guess_count"],
            "played_today": game_state.get("played_today", False)
        })

@app.route('/api/countries')
def get_countries():
    """Get list of all country names"""
    countries = [flag["country"] for flag in FLAGS]
    return jsonify(countries)

@app.route('/api/guess', methods=['POST'])
def check_guess():
    data = request.json
    guess = data.get('guess', '').strip()
    mode = data.get('mode', 'daily')
    target_country = data.get('country', '').strip()
    guess_count = data.get('guess_count', 0)

    if not guess or not target_country:
        return jsonify({"error": "Invalid guess or country"}), 400

    # Create a list of all valid country names for validation
    valid_countries = [flag["country"] for flag in FLAGS]

    # Find the matching country (case-insensitive)
    actual_guess = None
    guess_lower = guess.lower().strip()

    # First try exact match
    for valid_country in valid_countries:
        if valid_country.lower().strip() == guess_lower:
            actual_guess = valid_country
            break
    
    # If no exact match, try partial matching for common variations
    if not actual_guess:
        for valid_country in valid_countries:
            # Handle common variations like "USA" for "United States"
            if guess_lower in ["usa", "united states of america"] and valid_country.lower() == "united states":
                actual_guess = valid_country
                break
            elif guess_lower in ["uk", "britain", "great britain"] and valid_country.lower() == "england":
                actual_guess = valid_country
                break
            elif guess_lower == "south korea" and valid_country.lower() == "south korea":
                actual_guess = valid_country
                break
            elif guess_lower == "north korea" and valid_country.lower() == "north korea":
                actual_guess = valid_country
                break

    # If no exact match found, try autocorrect
    if not actual_guess:
        suggestion = get_autocorrect_suggestion(guess)
        if suggestion:
            return jsonify({
                "error": f"Did you mean '{suggestion}'?",
                "suggestion": suggestion
            }), 400
        else:
            return jsonify({"error": f"'{guess}' is not a valid country name"}), 400

    # Check if the guess matches the target country (case-insensitive)
    won = (actual_guess.lower().strip() == target_country.lower().strip())

    if mode == 'daily':
        # Get current daily game state
        game_state = get_daily_game_state()
        
        # Check if game is already completed or played today
        if game_state["completed"] or game_state.get("played_today", False):
            return jsonify({"error": "Daily game already completed for today"}), 400
        
        # Mark as played today on first guess
        game_state["played_today"] = True
        
        # Add guess to game state
        game_state["guesses"].append(actual_guess)
        game_state["guess_count"] = len(game_state["guesses"])
        
        # Check if won or lost
        if won:
            game_state["completed"] = True
            game_state["won"] = True
            # Update stats for daily mode wins
            stats = load_stats()
            save_stats(stats["wins"] + 1, stats["losses"], stats["games_played"] + 1)
        elif len(game_state["guesses"]) >= 3:
            game_state["completed"] = True
            game_state["won"] = False
            # Update stats for daily mode losses
            stats = load_stats()
            save_stats(stats["wins"], stats["losses"] + 1, stats["games_played"] + 1)
        
        # Save updated game state
        save_daily_game_state(game_state)

        return jsonify({
            "correct": won,
            "answer": target_country if game_state["completed"] else None,
            "guess_count": game_state["guess_count"],
            "completed": game_state["completed"],
            "won": game_state["won"]
        })
    else:
        # Unlimited mode
        guess_count += 1
        game_ended = guess_count >= 3 and not won

        return jsonify({
            "correct": won,
            "game_ended": game_ended,
            "answer": target_country if (won or game_ended) else None,
            "guess_count": guess_count
        })

@app.route('/api/hint', methods=['POST'])
def get_hint():
    data = request.json
    mode = data.get('mode', 'daily')
    
    if mode == 'daily':
        # Get current daily game state
        game_state = get_daily_game_state()
        
        # Check if game is already completed or played today
        if game_state["completed"] or game_state.get("played_today", False):
            return jsonify({"error": "Daily game already completed for today"}), 400
            
        country = game_state["country"]
        continent = game_state["continent"]
        capital = game_state["capital"]
        hints_used = game_state["hints_used"]
    else:
        # Unlimited mode uses client-provided data
        country = data.get('country')
        continent = data.get('continent')
        capital = data.get('capital')
        hints_used = data.get('hints_used', [])

    # Available hint types
    available_hints = []

    if 'continent' not in hints_used:
        available_hints.append(('continent', f"This country is in {continent}"))

    if 'first_letter' not in hints_used:
        available_hints.append(('first_letter', f"The country starts with '{country[0]}'"))

    if 'length' not in hints_used:
        available_hints.append(('length', f"The country name has {len(country)} letters"))

    if 'capital' not in hints_used:
         available_hints.append(('capital', f"The capital of this country is {capital}"))

    if not available_hints:
        return jsonify({"error": "No more hints available"})

    # Get a random hint
    hint_type, hint_text = random.choice(available_hints)

    # For daily mode, update game state
    if mode == 'daily':
        game_state["hints_used"].append(hint_type)
        save_daily_game_state(game_state)

    # Calculate remaining hints after this one is used
    remaining_hints = len(available_hints) - 1
    
    return jsonify({
        "hint": hint_text,
        "hint_type": hint_type,
        "hints_remaining": remaining_hints
    })

@app.route('/api/streak')
def get_streak():
    """Calculate current streak based on consecutive daily wins"""
    streak = calculate_streak()
    return jsonify({"streak": streak})

@app.route('/api/stats')
def get_stats():
    """Get win/loss statistics"""
    stats = load_stats()
    win_percentage = 0
    if stats["games_played"] > 0:
        win_percentage = round((stats["wins"] / stats["games_played"]) * 100, 1)

    return jsonify({
        "wins": stats["wins"],
        "losses": stats["losses"],
        "games_played": stats["games_played"],
        "win_percentage": win_percentage
    })

@app.route('/')
def home():
    return render_template('index.html')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
