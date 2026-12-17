"""Generate a fictional policy manual and answer-key queries; no real policy data."""
from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit

ROOT = Path(__file__).resolve().parent
# topic, rule, unit, owner, process, record, exception
TOPICS = [
('Password rotation','password renewal interval','days','identity administrator','reset credentials through the identity portal','credential audit log','suspected compromise'),
('Incident reporting','incident reporting deadline','hours','safety officer','submit the incident form to the safety desk','incident register','immediate danger'),
('Expense reimbursement','expense submission deadline','days','finance analyst','attach itemized receipts and submit the claim','expense ledger','missing receipt'),
('Data retention','record retention period','months','records manager','classify records and apply the retention schedule','retention register','legal hold'),
('Backup recovery','backup verification interval','days','backup operator','restore a sample archive into an isolated environment','restore test log','failed restoration'),
('Vendor onboarding','vendor review deadline','days','procurement officer','check supplier registration and approval documents','supplier register','unverified supplier'),
('Remote access','remote session timeout','minutes','network administrator','authenticate through the managed VPN','access log','unrecognized device'),
('Leave requests','leave request notice period','days','HR coordinator','submit a request through the employee portal','leave register','medical emergency'),
('Equipment inspection','equipment inspection interval','days','maintenance lead','inspect protective guards and operating controls','inspection checklist','damaged equipment'),
('Customer complaints','complaint response deadline','hours','service manager','record the complaint and assign an investigator','complaint tracker','critical escalation'),
('Security patches','patch installation deadline','days','systems engineer','test approved updates before installation','patch inventory','incompatible dependency'),
('Travel approval','travel approval lead time','days','travel coordinator','submit itinerary and estimated costs for approval','travel register','urgent business trip'),
('Access reviews','access review interval','days','access reviewer','compare granted privileges with job responsibilities','access review log','departed employee'),
('Inventory checks','inventory count interval','days','warehouse lead','reconcile physical stock against inventory records','stock register','missing asset'),
('Training renewal','training renewal interval','months','training coordinator','schedule refresher instruction and assessment','training register','expired certification'),
('Contract review','contract review deadline','days','legal analyst','review proposed terms and document approval','contract register','nonstandard clause'),
('Waste disposal','waste collection interval','days','facilities officer','segregate material and arrange approved collection','disposal manifest','hazardous material'),
('Change management','change review notice period','hours','change manager','document rollback steps and request approval','change log','emergency change'),
('Privacy requests','privacy request response deadline','days','privacy officer','verify the requester and locate relevant records','privacy request register','identity mismatch'),
('Fire drills','fire drill interval','months','emergency coordinator','schedule an evacuation exercise and review attendance','drill register','unsafe evacuation route'),
]
SITES = ['Chennai','Coimbatore','Madurai','Salem','Trichy','Erode','Hosur','Karur','Vellore','Tirunelveli']

def generate():
    path = ROOT/'data'/'policy_manual.pdf'
    path.parent.mkdir(exist_ok=True)
    pdf = canvas.Canvas(str(path), pagesize=A4)
    pdf.setTitle('Fictional Operations Policy Manual - Training Dataset')
    queries = []
    w,h = A4
    for ti,(topic,rule,unit,owner,process,record,exception) in enumerate(TOPICS):
        for si,site in enumerate(SITES):
            page=ti*len(SITES)+si+1
            value= (ti%5+1)*5+si*2
            evidence=f'{rule.capitalize()} is {value} {unit}.'
            paragraphs = [
                f'POLICY: {site} office - {topic}. The {owner} is accountable for this control. {evidence} This requirement applies to routine operations and must be communicated to all responsible employees during induction and periodic briefings.',
                f'PROCEDURE: At {site}, staff must {process}. The assigned {owner} checks the request for completeness, confirms approval where required, and documents the outcome. Requests must follow the approved process even when operational schedules are busy.',
                f'RECORDS: The {site} {record} must include the request reference, date, assigned owner, decision and supporting evidence. Records must be accessible to authorized reviewers. The supervisor checks unresolved items during the regular operational review.',
                f'EXCEPTION: If there is a case of {exception}, the {site} team must notify the {owner} and document the reason for deviation. An exception does not remove the obligation to follow other applicable controls. Corrective actions are tracked until closure.'
            ]
            pdf.setFillColorRGB(.13,.22,.31);pdf.setFont('Helvetica-Bold',18)
            pdf.drawString(42,h-55,topic)
            pdf.setFont('Helvetica',11);pdf.drawString(42,h-75,f'{site} | Policy {page:03d} | Synthetic training material')
            y=h-120
            for p in paragraphs:
                pdf.setFont('Helvetica',12)
                for line in simpleSplit(p,'Helvetica',12,w-84):
                    pdf.drawString(42,y,line);y-=17
                y-=18
            assert y>75
            pdf.setFont('Helvetica',9);pdf.drawString(42,40,f'Fictional example only | Page {page} of 200')
            pdf.showPage()
            if si == (ti*3+2)%len(SITES):
                queries.append({'question':f'At the {site} office, what is the {rule} under {topic}?','page':page,'evidence':evidence})
                if ti%2==0:
                    queries.append({'question':f'Which record must staff maintain for {topic} in {site}?','page':page,'evidence':f'{site} {record} must include'})
    pdf.save()
    (ROOT/'data'/'questions.json').write_text(json.dumps(queries,indent=2),encoding='utf-8')

if __name__=='__main__':
    generate()
