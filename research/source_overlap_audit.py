"""Source identity audit across declared evaluation populations; no model scores."""
import itertools,json,collections
from research.artifacts import ROOT,sha256,write_json
from research.audit import dataset_manifest

def source_overlap(groups):
    sources={name:{r["source_id"] for r in rows} for name,rows in groups.items()}
    duplicates={name:{key:count for key,count in collections.Counter(r["source_id"] for r in rows).items() if count>1}
                for name,rows in groups.items()}
    return {"groups":{name:{"clips":len(rows),"sources":len(sources[name]),"repeated_sources":duplicates[name]}
                      for name,rows in groups.items()},
            "pairs":[{"first":a,"second":b,"shared_sources":sorted(sources[a]&sources[b]),
                      "n_shared_sources":len(sources[a]&sources[b])}
                     for a,b in itertools.combinations(groups,2)]}

def main():
    manifest,_=dataset_manifest()
    split_path=ROOT/"configs/llp_development_split.json"
    split=json.loads(split_path.read_text(encoding="utf-8"))
    lookup={r["clip_id"]:r for r in manifest["rows"] if r["dataset"]=="LLP"}
    groups={"LLP_development_declared":[lookup[key] for key in split["development"]],
            "LLP_confirmation_declared":[lookup[key] for key in split["confirmation"]],
            "LLP_test_declared":[r for r in manifest["rows"] if r["dataset"]=="LLP" and r["split"]=="test"],
            "AVE_test_declared":[r for r in manifest["rows"] if r["dataset"]=="AVE"]}
    inputs={"configs/llp_development_split.json":sha256(split_path)}
    for name in ("development","confirmation","test"):
        p=ROOT/"configs"/("llp_"+name+"_available.json")
        if not p.exists():continue
        groups["LLP_"+name+"_frozen_available"]=[lookup[key] for key in json.loads(p.read_text(encoding="utf-8"))]
        inputs[p.relative_to(ROOT).as_posix()]=sha256(p)
    result=source_overlap(groups)|{"annotation_sha256":manifest["annotation_sha256"],
        "population_inputs_sha256":inputs,"generator_sha256":sha256(ROOT/"research/source_overlap_audit.py"),
        "interpretation":"YouTube source-ID overlap, not proof of identical temporal crops; conservative independence audit",
        "policy":"Report full AVE canonical transfer and a source-disjoint sensitivity if development sources overlap"}
    write_json(ROOT/"results/processed/populations/source_overlap.json",result)
    print(json.dumps({"groups":result["groups"],"nonempty_distinct_split_pairs":[r for r in result["pairs"]
        if r["n_shared_sources"] and ("AVE" in r["first"] or "AVE" in r["second"])]}),flush=True)

if __name__=="__main__":main()
