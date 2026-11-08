from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from fastapi import APIRouter
from app.database import get_db

router = APIRouter(tags=["Rendimiento Comercial & Métricas"])

@router.get("/v1/commercial-performance/summary")
@router.get("/commercial-performance/summary")
def commercial_performance_summary(daily_target: int = 8):
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = now - timedelta(days=7)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    days_14_ago = now - timedelta(days=14)

    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT COUNT(*) as cnt FROM commercial_logs WHERE occurred_at >= %s", (today_start,))
            total_today = int((cur.fetchone() or {"cnt": 0})["cnt"])

            cur.execute("SELECT COUNT(*) as cnt FROM commercial_logs WHERE occurred_at >= %s", (week_start,))
            total_week = int((cur.fetchone() or {"cnt": 0})["cnt"])

            cur.execute("SELECT COUNT(*) as cnt FROM commercial_logs WHERE occurred_at >= %s", (month_start,))
            total_month = int((cur.fetchone() or {"cnt": 0})["cnt"])

            cur.execute("SELECT MAX(occurred_at) as last_act FROM commercial_logs;")
            last_act_row = cur.fetchone()
            last_act_dt = last_act_row["last_act"] if last_act_row else None
            last_act_str = last_act_dt.strftime("%H:%M") if last_act_dt else "Sin registro hoy"

            cur.execute("SELECT COUNT(*) as cnt FROM customers;")
            total_cust = int((cur.fetchone() or {"cnt": 0})["cnt"])

            cur.execute("SELECT COUNT(*) as cnt, COALESCE(SUM(estimated_value), 0) as val FROM proposals;")
            p_res = cur.fetchone() or {"cnt": 0, "val": 0.0}
            prop_count = int(p_res["cnt"])
            prop_val = float(p_res["val"])

            cur.execute("SELECT COUNT(*) FROM customers WHERE status = 'PROSPECTO_AGENDADO';")
            agendados = int((cur.fetchone() or {"count": 0})["count"])

            cur.execute("""
                SELECT COUNT(*) as cnt FROM proposals p
                WHERE p.status = 'DIAGNOSTIC_SCHEDULED'
                  AND p.created_at < %s
                  AND NOT EXISTS (
                      SELECT 1 FROM commercial_logs cl 
                      WHERE cl.customer_nit = p.customer_nit 
                        AND cl.occurred_at >= p.created_at
                  );
            """, (now - timedelta(hours=24),))
            unattended_requests = int((cur.fetchone() or {"cnt": 0})["cnt"])

            cur.execute("""
                SELECT COUNT(*) as cnt FROM customers c
                WHERE c.updated_at < %s
                  AND NOT EXISTS (
                      SELECT 1 FROM commercial_logs cl
                      WHERE cl.customer_nit = c.nit
                        AND cl.occurred_at >= %s
                  );
            """, (now - timedelta(days=30), now - timedelta(days=30)))
            abandoned_accounts = int((cur.fetchone() or {"cnt": 0})["cnt"])

            compliance_pct = min(100, round((total_today / max(daily_target, 1)) * 100))
            if total_today >= daily_target:
                status_code, status_label, status_class = "META_CUMPLIDA", "Meta Cumplida", "badge-emerald"
                active_today, inactive_today = 1, 0
            elif total_today > 0:
                status_code, status_label, status_class = "ACTIVO_HOY", f"En Progreso ({total_today}/{daily_target})", "badge-cyan"
                active_today, inactive_today = 1, 0
            else:
                status_code, status_label, status_class = "SIN_ACTIVIDAD_HOY", "Sin Actividad Hoy", "badge-rose"
                active_today, inactive_today = 0, 1

            leaderboard = [
                {
                    "username": "fabian.alarcon",
                    "full_name": "Fabián Andrés Alarcón Chávez",
                    "role": "DIRECTOR_COMERCIAL",
                    "acts_today": total_today,
                    "daily_target": daily_target,
                    "compliance_pct": compliance_pct,
                    "acts_week": total_week,
                    "acts_month": total_month,
                    "total_assigned_customers": total_cust,
                    "dormant_15d": 0,
                    "abandoned_30d": abandoned_accounts,
                    "quoted_count": prop_count,
                    "quoted_val": prop_val,
                    "closed_count": 0,
                    "closed_val": 0.0,
                    "closing_ratio": 0.0,
                    "last_activity": last_act_str,
                    "status_code": status_code,
                    "status_label": status_label,
                    "status_class": status_class
                }
            ]

            cur.execute("""
                SELECT COALESCE(interaction_type, 'CANAL_DIRECTO') as ch, COUNT(*) as cnt
                FROM commercial_logs
                GROUP BY ch
                ORDER BY cnt DESC;
            """)
            channels = [{"channel": r["ch"], "cnt": int(r["cnt"])} for r in cur.fetchall()]

            cur.execute("""
                SELECT DATE(occurred_at) as log_date, COUNT(*) as cnt
                FROM commercial_logs
                WHERE occurred_at >= %s
                GROUP BY log_date
                ORDER BY log_date ASC;
            """, (days_14_ago,))
            trend_map = {r["log_date"].strftime("%Y-%m-%d"): int(r["cnt"]) for r in cur.fetchall()}

            effort_trend = []
            for i in range(14, -1, -1):
                d = (now - timedelta(days=i)).strftime("%Y-%m-%d")
                d_obj = datetime.strptime(d, "%Y-%m-%d")
                effort_trend.append({
                    "date": d,
                    "label": d_obj.strftime("%d/%m"),
                    "count": trend_map.get(d, 0)
                })

            return {
                "kpis": {
                    "total_today": total_today,
                    "total_week": total_week,
                    "total_month": total_month,
                    "team_daily_target": daily_target,
                    "active_advisors_today": active_today,
                    "inactive_advisors_today": inactive_today,
                    "unattended_requests_24h": unattended_requests,
                    "abandoned_accounts_30d": abandoned_accounts,
                    "total_proposals": prop_count,
                    "active_pipeline": prop_val,
                    "scheduled_diagnostics": agendados,
                    "won_deals": 0
                },
                "advisors_leaderboard": leaderboard,
                "channels_breakdown": channels,
                "effort_trend_14d": effort_trend,
                "generated_at": now.strftime("%Y-%m-%d %H:%M:%S")
            }

@router.get("/v1/commercial-performance/abandoned-accounts")
@router.get("/commercial-performance/abandoned-accounts")
def get_abandoned_accounts(min_days: int = 30, limit: int = 25):
    with get_db() as db:
        with db.cursor() as cur:
            threshold = datetime.now() - timedelta(days=min_days)
            cur.execute("""
                SELECT c.nit, c.company_name, c.updated_at,
                       MAX(cl.occurred_at) as last_act
                FROM customers c
                LEFT JOIN commercial_logs cl ON cl.customer_nit = c.nit
                GROUP BY c.nit, c.company_name, c.updated_at
                HAVING (MAX(cl.occurred_at) < %s OR (MAX(cl.occurred_at) IS NULL AND c.updated_at < %s))
                ORDER BY last_act ASC NULLS FIRST
                LIMIT %s;
            """, (threshold, threshold, limit))
            rows = cur.fetchall()
            accounts = []
            for r in rows:
                last_dt = r["last_act"] or r["updated_at"]
                days_inactive = (datetime.now() - last_dt).days if last_dt else min_days
                accounts.append({
                    "nit": r["nit"],
                    "company_name": r["company_name"],
                    "advisor_name": "Fabián Andrés Alarcón Chávez",
                    "days_inactive": days_inactive,
                    "last_interaction": last_dt.strftime("%d/%m/%Y") if last_dt else "Sin registro"
                })
            return {"accounts": accounts}
