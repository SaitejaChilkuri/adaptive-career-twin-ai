from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from typing import Optional, Dict, Any, List
from app.services.resume_parser import resume_parser
from app.core.engines import extractor, analyzer, path_generator, metrics
from app.core.graph_db import neo4j_db
from pydantic import BaseModel
import asyncio

router = APIRouter()

# In-memory store for demo. In production, save to MongoDB via `motor`
DEMO_STATE = {
    "user_skills": [],
    "jd_skills": {},
    "gap_analysis": {},
    "roadmap": [],
    "metrics": {}
}

class AnalyzeRequest(BaseModel):
    generate_roadmap: bool = True

@router.post("/upload")
async def upload_documents(
    resume: UploadFile = File(...),
    jd_text: str = Form(None)
):
    try:
        # Extract Text
        content = await resume.read()
        resume_text = resume_parser.parse_pdf(content)
        
        # Async run the LLM extraction
        user_skills_task = asyncio.create_task(extractor.extract_from_resume(resume_text))
        
        jd_skills_task = None
        if jd_text:
            jd_skills_task = asyncio.create_task(extractor.extract_from_jd(jd_text))
            
        # Await
        DEMO_STATE["user_skills"] = await user_skills_task
        if jd_skills_task:
            DEMO_STATE["jd_skills"] = await jd_skills_task
            
        return {"status": "success", "user_skills": DEMO_STATE["user_skills"], "jd_skills": DEMO_STATE["jd_skills"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze")
async def trigger_analysis(req: AnalyzeRequest):
    if not DEMO_STATE["user_skills"] or not DEMO_STATE["jd_skills"]:
        raise HTTPException(status_code=400, detail="Missing resume or JD data. Please upload first.")
        
    gap = analyzer.analyze_gap(DEMO_STATE["user_skills"], DEMO_STATE["jd_skills"])
    DEMO_STATE["gap_analysis"] = gap
    
    if req.generate_roadmap:
        missing_skills = gap["missing_required"] + gap["missing_nice_to_have"]
        user_skill_names = [s["name"] for s in DEMO_STATE["user_skills"]]
        
        roadmap = await path_generator.generate_learning_path(missing_skills, user_skill_names)
        DEMO_STATE["roadmap"] = roadmap
        
        calc_metrics = metrics.calculate_metrics(gap, roadmap)
        DEMO_STATE["metrics"] = calc_metrics
        
    return {"status": "success", "gap_analysis": gap, "roadmap": DEMO_STATE.get("roadmap", []), "metrics": DEMO_STATE.get("metrics", {})}

@router.get("/profile")
async def get_profile():
    return {
        "user_skills": DEMO_STATE["user_skills"],
        "metrics": DEMO_STATE["metrics"],
        "learning_progress": 0  # mock value
    }

@router.get("/roadmap")
async def get_roadmap():
    return {
        "roadmap": DEMO_STATE["roadmap"],
        "metrics": DEMO_STATE["metrics"]
    }

@router.get("/graph/skills")
async def get_skill_graph():
    # Return nodes and edges for reactflow
    nodes = []
    edges = []
    
    async with neo4j_db.driver.session() as session:
        result = await session.run("MATCH (n:Skill)-[r:PREREQUISITE_FOR]->(m:Skill) RETURN n.name AS source, m.name AS target")
        records = await result.data()
        
        node_set = set()
        for i, rec in enumerate(records):
            source = rec["source"]
            target = rec["target"]
            
            if source not in node_set:
                nodes.append({"id": source, "data": {"label": source}, "position": {"x": 100 * (i%3), "y": 100 * (i%3)}})
                node_set.add(source)
            if target not in node_set:
                nodes.append({"id": target, "data": {"label": target}, "position": {"x": 150 * (i%3), "y": 150 * (i%3)}})
                node_set.add(target)
                
            edges.append({
                "id": f"e_{source}_{target}",
                "source": source,
                "target": target,
                "animated": True
            })
            
    return {"nodes": nodes, "edges": edges}
