from app.services.llm_service import llm_service
from app.services.embedding_service import embedding_service
from app.core.graph_db import neo4j_db
from typing import List, Dict, Any

class SkillExtractionEngine:
    async def extract_from_resume(self, text: str) -> List[Dict[str, str]]:
        prompt = f"Extract skills and proficiency levels from the following resume:\n{text}"
        result = await llm_service.generate_json(prompt)
        # Expecting {"skills": [{"name": "...", "level": "..."}]}
        return result.get("skills", [])

    async def extract_from_jd(self, text: str) -> Dict[str, List[str]]:
        prompt = f"Extract required and nice_to_have skills from the following JD:\n{text}"
        result = await llm_service.generate_json(prompt)
        return {
            "required_skills": result.get("required_skills", []),
            "nice_to_have": result.get("nice_to_have", [])
        }

class SkillGapAnalyzer:
    def analyze_gap(self, user_skills: List[Dict[str, str]], jd_skills: Dict[str, List[str]]) -> Dict[str, Any]:
        user_skill_names = [s["name"].lower() for s in user_skills]
        required = jd_skills.get("required_skills", [])
        nice_to_have = jd_skills.get("nice_to_have", [])
        
        missing_required = [s for s in required if s.lower() not in user_skill_names]
        missing_nice = [s for s in nice_to_have if s.lower() not in user_skill_names]
        
        return {
            "missing_required": missing_required,
            "missing_nice_to_have": missing_nice,
            "user_skills": user_skills,
            "match_percentage": round((len(required) - len(missing_required)) / max(len(required), 1) * 100, 2)
        }

class PathGenerator:
    async def generate_learning_path(self, missing_skills: List[str], user_skills: List[str]) -> List[Any]:
        # Using neo4j to traverse relationships for each missing skill
        roadmap = []
        async with neo4j_db.driver.session() as session:
            for target_skill in missing_skills:
                # Find prerequisites that the user doesn't already have
                query = """
                MATCH path = (p:Skill)-[:PREREQUISITE_FOR*]->(t:Skill {name: $target})
                WHERE NOT p.name IN $user_skills
                RETURN [n IN nodes(path) | n.name] AS prerequisites
                ORDER BY length(path) DESC
                LIMIT 1
                """
                result = await session.run(query, target=target_skill, user_skills=user_skills)
                record = await result.single()
                
                if record and record["prerequisites"]:
                    path_nodes = record["prerequisites"]
                else:
                    path_nodes = [target_skill]
                
                # Fetch reasoning for this cluster
                prompt = f"Why is learning {target_skill} important, and how does it connect to {path_nodes[0] if path_nodes else 'the role'}?"
                reasoning = await llm_service.generate_json(prompt)
                
                roadmap.append({
                    "target_skill": target_skill,
                    "learning_path": path_nodes,
                    "reasoning": reasoning.get("reasoning", "Essential for the role requirements.")
                })
                
        return roadmap

class MetricsSystem:
    def calculate_metrics(self, gap_analysis: Dict[str, Any], roadmap: List[Any]) -> Dict[str, Any]:
        # Simple heuristic metrics
        skills_to_learn = sum(len(r.get("learning_path", [])) for r in roadmap)
        time_saved_hours = skills_to_learn * 5 # Assuming targeted paths save 5 hours per skill vs generic
        
        return {
            "skill_coverage_percent": gap_analysis.get("match_percentage", 0),
            "estimated_time_saved_hours": time_saved_hours
        }

extractor = SkillExtractionEngine()
analyzer = SkillGapAnalyzer()
path_generator = PathGenerator()
metrics = MetricsSystem()
