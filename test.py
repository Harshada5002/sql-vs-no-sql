import json

# ------------------ Depth Calculation ------------------
def get_json_depth(obj):
    if isinstance(obj, dict):
        if not obj:
            return 1
        return 1 + max(get_json_depth(v) for v in obj.values())
    elif isinstance(obj, list):
        if not obj:
            return 1
        return 1 + max(get_json_depth(item) for item in obj)
    else:
        return 0

def depth_score(json_obj, threshold=3, weight=0.4):
    depth = get_json_depth(json_obj)
    return weight if depth > threshold else 0

# ------------------ Array Type Calculation ------------------
def array_level(json_obj):
    if isinstance(json_obj, dict):
        for v in json_obj.values():
            if array_level(v) == 1:
                return 1
        return 0
    elif isinstance(json_obj, list):
        if any(isinstance(item, dict) for item in json_obj):
            return 1
        for item in json_obj:
            if array_level(item) == 1:
                return 1
        return 0
    else:
        return 0

def array_score(json_obj, weight=0.35):
    return weight if array_level(json_obj) == 1 else 0

# ------------------ Schema Consistency Calculation ------------------
def schema_consistency_score(json_obj, weight=0.25):
    def check_inconsistency(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                if check_inconsistency(v):
                    return True
            return False
        elif isinstance(obj, list):
            obj_arrays = [i for i in obj if isinstance(i, dict)]
            if len(obj_arrays) > 1:
                key_sets = [set(i.keys()) for i in obj_arrays]
                first_keys = key_sets[0]
                for k in key_sets[1:]:
                    if k != first_keys:
                        return True
            for item in obj:
                if check_inconsistency(item):
                    return True
            return False
        else:
            return False
    inconsistent = check_inconsistency(json_obj)
    return weight if inconsistent else 0

# ------------------ Total Score and SQL/NoSQL Decision ------------------
def classify_json(json_obj, threshold=0.5):
    d_score = depth_score(json_obj)
    a_score = array_score(json_obj)
    s_score = schema_consistency_score(json_obj)
    
    total_score = d_score + a_score + s_score
    decision = "NoSQL" if total_score >= threshold else "SQL"
    
    print(f"Depth score: {d_score}")
    print(f"Array score: {a_score}")
    print(f"Schema consistency score: {s_score}")
    print(f"Total score: {total_score}")
    print(f"Classification: {decision}")
    return decision

# ------------------ Main Execution ------------------
if __name__ == "__main__":
    # Load JSON file
    file_path = input("Enter path to JSON file: ")
    with open(file_path, "r") as f:
        data = json.load(f)
    
    classify_json(data)
