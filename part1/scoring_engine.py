from typing import List, Dict, Any
import math


class ScoringEngine:
    """processes predictions and scores them based on the yaml spec"""
    
    def __init__(self):
        # nothing to initialize really
        pass

    def process(self, predictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not isinstance(predictions, list):
            raise TypeError("predictions must be a list")

        # group by sector first
        sectors = {}
        for p in predictions:
            self._validate_input(p)
            if p["sector"] not in sectors:
                sectors[p["sector"]] = []
            sectors[p["sector"]].append(p)

        # calc mean and stddev for each sector
        sector_stats = {}
        for sector, items in sectors.items():
            scores = [i["raw_score"] for i in items]
            mean = sum(scores) / len(scores)
            
            # population variance
            var = 0
            for x in scores:
                var += (x - mean) ** 2
            var = var / len(scores)
            stddev = math.sqrt(var)

            sector_stats[sector] = {"mean": mean, "stddev": stddev}

        results = []

        for p in predictions:
            sector = p["sector"]
            stats = sector_stats[sector]
            
            excluded = False
            reasons = []

            # z-score normalization
            if stats["stddev"] == 0:
                normalized = 0.0  # cant divide by zero
            else:
                normalized = (p["raw_score"] - stats["mean"]) / stats["stddev"]

            # filtering - spec says exclude if these conditions arent met
            if p["confidence"] < 0.3:
                excluded = True
                reasons.append("confidence < 0.3")

            if abs(normalized) < 0.5:
                excluded = True
                reasons.append("abs(normalized_score) < 0.5")

            # apply confidence adjustment
            final = normalized * p["confidence"]

            # clip to bounds
            if final < -3.0:
                final = -3.0
            if final > 3.0:
                final = 3.0

            results.append({
                "ticker": p["ticker"],
                "final_score": final,
                "sector": sector,
                "excluded": excluded,
                "exclusion_reason": "; ".join(reasons) if excluded else None
            })

        return results

    def _validate_input(self, p: Dict[str, Any]):
        # check required fields
        for field in ["ticker", "raw_score", "confidence", "sector"]:
            if field not in p:
                raise ValueError(f"Missing field: {field}")

        if not isinstance(p["ticker"], str):
            raise TypeError("ticker must be string")

        if not isinstance(p["raw_score"], (int, float)):
            raise TypeError("raw_score must be numeric")

        if not isinstance(p["confidence"], (int, float)):
            raise TypeError("confidence must be numeric")

        if p["confidence"] < 0 or p["confidence"] > 1:
            raise ValueError("confidence out of bounds")

        if not isinstance(p["sector"], str):
            raise TypeError("sector must be string")
