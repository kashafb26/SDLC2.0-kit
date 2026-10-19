"""Grade brd-generator eval runs against the assertions in each eval_metadata.json.

Usage: python3 grade.py <workspace>/iteration-N
Expects <iteration>/eval-*/<config>/run-*/outputs/BRD*.md and writes grading.json next to each outputs/.
"""
import json,re,glob,os,sys
W=sys.argv[1]

def section(t,name):
    """Text of the first heading matching name, up to the next heading of same or higher level."""
    m=re.search(rf"^(#+)[^\n]*{name}[^\n]*\n",t,re.I|re.M)
    if not m: return ""
    rest=t[m.end():]; e=re.search(rf"^#{{1,{len(m.group(1))}}} ",rest,re.M)
    return rest[:e.start()] if e else rest

def venue_checks(t):
    r=[]
    t=t.replace("**","")  # ignore bold markup when matching phrases
    ents=["Venue","Space","Organiser","Venue Manager","Booking","Deposit","Invoice","Waitlist Entry"]
    miss=[e for e in ents if not re.search(rf"\b{e}\b",t)]
    r.append((not miss,f"missing entities: {miss}" if miss else "all 8 entity names used"))
    # synonyms outside quotes of the source ("reservation calendar")
    syn=[m.group(0) for m in re.finditer(r"\b(reservations?|requests?)\b",t,re.I)
         if not re.search(r"reservation calendar|\"reservation",t[max(0,m.start()-30):m.end()+30],re.I)
         and m.group(0).lower().startswith("reservation")]
    r.append((not syn,f"generic synonyms used: {syn[:5]}" if syn else "no 'Reservation' renaming"))
    states=["Enquiry","Provisional","Confirmed","In Progress","Completed","Cancelled","Expired","No-Show"]
    miss=[s for s in states if not re.search(re.escape(s),t,re.I)]
    r.append((not miss,f"missing states: {miss}" if miss else "all 8 states present"))
    rules={"72h":r"72[- ]?hour","25%":r"25 ?%","max 2":r"(at most|max(imum)?|no more than)\s*(2|two)\b","30 days":r"30 days","14 days":r"14 days","£50":r"£ ?50","VM full refund":r"(in full|full refund)","FIFO":r"(first[- ]come|FIFO)","24h offer":r"24 ?hours?","override":r"overrid","capacity":r"capacity"}
    miss=[k for k,p in rules.items() if not re.search(p,t,re.I)]
    r.append((not miss,f"missing rule specifics: {miss}" if miss else "all rule specifics captured"))
    oos=section(t,"out of scope")
    # only flag bullets whose subject is a source-stated concept, not passing mentions
    bad=[w for w in ["Waitlist","Deposit","No-Show","Expired","refund","cancell","lifecycle"] if re.search(rf"^\s*[-*]\s*{w}",oos,re.I|re.M)]
    xero=bool(re.search("xero",oos,re.I))
    r.append((not bad and xero,f"out-of-scope mentions {bad}; xero listed={xero}"))
    oq=section(t,"open questions")
    r.append((bool(re.search(r"\bhold\b",oq,re.I)),"'Hold' raised in Open Questions" if re.search(r"\bhold\b",oq,re.I) else "'Hold' not in Open Questions"))
    return r
def ev(n,t,fname):
    r=[]
    ok=bool(re.match(r"BRD-(\d+|[A-Z]+-\d+|\d{4}-\d{2}-\d{2})-[a-z0-9-]+\.md$",fname))
    r.append((ok,f"filename {fname}"))
    secs={"document control/source":r"(document control|^\|\s*source\s*\|)","in scope":r"in scope","out of scope":r"out of scope","numbered FR":r"\bFR-?\d+","given/when/then":r"\bgiven\b.*\bwhen\b.*\bthen\b","assumptions":r"^#+.*assumption","open questions":r"^#+.*open question"}
    miss=[k for k,p in secs.items() if not re.search(p,t,re.I|re.M)]
    r.append((not miss,"missing: "+", ".join(miss) if miss else "all core sections present"))
    tags=len(re.findall(r"\|\s*(Source|Inferred|Codebase)\b",t))
    r.append((tags>=5,f"{tags} table cells tagged Source/Inferred/Codebase"))
    if n=="venue-booking-complex-domain":
        return r+venue_checks(t)
    files=set(re.findall(r"(app/components/\w+\.jsx|app/(?:page|layout)\.js|public/[\w.-]+)",t))
    r.append((bool(files),f"cites {sorted(files)}"))
    S={"resume-download-pasted":[
        (r"(open question|Q-\d+).{0,400}(track|count|unique|analytics)",None),
        (r"(privacy|consent|GDPR|cookie)",None),
        (r"\b\d{2,}\s*(downloads|%)\b",'neg')],
     "contact-form-jira-file":[(r"web3forms",None),(r"(free|no (paid )?backend|cost)",None),(r"phone.{0,300}(comment|recruiter)|(comment|recruiter).{0,300}phone",None),(r"spam reduced",None)],
     "blog-github-issue-comments":[(r"\bMDX?\b|markdown",None),(r"comments?.{0,120}(out of scope|won.?t|deferred|later|v2|future)|(out of scope|won.?t|deferred).{0,200}comment",None),(r"search.{0,150}(out of scope|won.?t|defer|later|future|v2)",None),(r"(open graph|\bOG\b)",None)]}
    for p,mode in S[n]:
        m=re.search(p,t,re.I|re.S)
        if mode=='neg':
            # numeric targets presented: flag only if not near TBD/assumption
            bad=[x.group(0) for x in re.finditer(p,t,re.I) if not re.search(r"(TBD|assum|Q-\d|suggest|propos|baseline)",t[max(0,x.start()-200):x.end()+200],re.I)]
            r.append((not bad,f"unqualified numeric targets: {bad[:3]}"))
        else:
            r.append((bool(m),(m.group(0)[:160].replace('\n',' ') if m else "not found")))
    return r
for d in sorted(glob.glob(f"{W}/eval-*/*/run-*/outputs")):
    run=os.path.dirname(d); evdir=os.path.dirname(os.path.dirname(run)); n=re.sub(r"^eval-\d+-","",os.path.basename(evdir))
    f=[x for x in glob.glob(d+"/BRD*.md")][0]; t=open(f).read()
    meta=json.load(open(f"{evdir}/eval_metadata.json"))
    res=ev(n,t,os.path.basename(f))
    exps=[{"text":a,"passed":p,"evidence":e} for a,(p,e) in zip(meta["assertions"],res)]
    pc=sum(e["passed"] for e in exps)
    json.dump({"expectations":exps,"summary":{"passed":pc,"failed":len(exps)-pc,"total":len(exps),"pass_rate":round(pc/len(exps),2)}},open(run+"/grading.json","w"),indent=2)
    print(n,os.path.basename(os.path.dirname(run)),f"{pc}/{len(exps)}")
    for e in exps:
        if not e["passed"]: print("   FAIL",e["text"],"|",e["evidence"])
