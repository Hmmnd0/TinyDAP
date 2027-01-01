import json,collections,sys
d=json.load(open(sys.argv[1])); print(dict(collections.Counter(v["type"]+"/"+v["severity"][0] for v in d["violations"])),"UNCONN",len(d["unconnected_items"]))
if len(sys.argv)>2:
    for v in d["violations"]: print(v["type"],v["description"][-70:],[i["description"][:60]+str(i["pos"]) for i in v["items"]])
    for u in d["unconnected_items"]: print("U",[i["description"][:70]+str(i["pos"]) for i in u["items"]])
