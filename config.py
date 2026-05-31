AP_MODEL_STRUCTURE = {
    "objects": [
        "Avant-garde Social Issues",
        "People's Values",
        "Social Issues",
        "Technology and Resources",
        "Daily Spaces and User Experience",
        "Institutions"
    ],
    "arrows": {
        "Media":                  {"from": "Institutions",                    "to": "Social Issues",                    "description": "Media exposing institutional defects"},
        "Community Formation":    {"from": "Avant-garde Social Issues",       "to": "Social Issues",                    "description": "Communities addressing avant-garde issues"},
        "Cultural Arts Promotion":{"from": "Avant-garde Social Issues",       "to": "People's Values",                  "description": "Exhibition and transmission of issues through art"},
        "Standardization":        {"from": "Institutions",                    "to": "Technology and Resources",         "description": "Standardization of institutions into technology/resources"},
        "Communication":          {"from": "Social Issues",                   "to": "People's Values",                  "description": "Issue transmission via SNS etc."},
        "Organization":           {"from": "Social Issues",                   "to": "Technology and Resources",         "description": "Formation of organizations for problem solving"},
        "Meaning Attribution":    {"from": "People's Values",                 "to": "Daily Spaces and User Experience", "description": "Reasons for using products/services based on values"},
        "Products/Services":      {"from": "Technology and Resources",        "to": "Daily Spaces and User Experience", "description": "Creation of products/services using technology"},
        "Habituation":            {"from": "People's Values",                 "to": "Institutions",                     "description": "Institutionalization of habits based on values"},
        "Paradigm":               {"from": "Technology and Resources",        "to": "Avant-garde Social Issues",        "description": "New social issues from dominant technology"},
        "Business Ecosystem":     {"from": "Daily Spaces and User Experience","to": "Institutions",                     "description": "Networks of business stakeholders"},
        "Art (Social Criticism)": {"from": "Daily Spaces and User Experience","to": "Avant-garde Social Issues",        "description": "Presenting issues from discomfort with daily life"}
    }
}
