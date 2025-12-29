from __future__ import annotations

from typing import Callable, Dict, Any

from langgraph.graph import StateGraph, END

from .schemas import ProjectState
from .connectors.base import SearchConnector

from .nodes.interpreter import interpreter_node
from .nodes.rubric import rubric_node
from .nodes.planner import planner_node
from .nodes.calibrate import calibrate_node
from .nodes.search_exec import search_exec_node
from .nodes.dossier import dossier_node
from .nodes.evaluator import evaluator_node
from .nodes.critic import critic_node
from .nodes.synthesis import synthesis_node
from .nodes.feedback import feedback_node


def _wrap(node_fn: Callable[[ProjectState], ProjectState]) -> Callable[[Dict[str, Any]], Dict[str, Any]]:
    def _inner(state_dict: Dict[str, Any]) -> Dict[str, Any]:
        state = ProjectState.model_validate(state_dict)
        new_state = node_fn(state)
        return new_state.model_dump(mode="json")
    return _inner


def build_graph(connector: SearchConnector):
    capabilities = connector.capabilities()

    # Wrap nodes that need injected dependencies
    def _planner(state: ProjectState) -> ProjectState:
        return planner_node(state, capabilities)

    def _calibrate(state: ProjectState) -> ProjectState:
        return calibrate_node(state, connector)

    def _search_exec(state: ProjectState) -> ProjectState:
        return search_exec_node(state, connector)

    def _dossier(state: ProjectState) -> ProjectState:
        return dossier_node(state, connector)

    # Graph state is a plain dict (validated at node boundaries)
    g = StateGraph(dict)

    g.add_node("interpreter", _wrap(interpreter_node))
    g.add_node("rubric", _wrap(rubric_node))
    g.add_node("planner", _wrap(_planner))
    g.add_node("calibrate", _wrap(_calibrate))
    g.add_node("search_exec", _wrap(_search_exec))
    g.add_node("dossier", _wrap(_dossier))
    g.add_node("evaluator", _wrap(evaluator_node))
    g.add_node("critic", _wrap(critic_node))
    g.add_node("synthesis", _wrap(synthesis_node))
    g.add_node("feedback", _wrap(feedback_node))

    # Edges with conditional stop after each step
    def route_after(expected_last_step: str, next_node: str):
        def _route(state: Dict[str, Any]):
            target = state.get("target_step", "intake")
            last = state.get("last_step", "intake")
            if last == target or target == expected_last_step:
                return END
            return next_node
        return _route

    g.set_entry_point("interpreter")

    g.add_conditional_edges("interpreter", route_after("role_brief", "rubric"))
    g.add_conditional_edges("rubric", route_after("rubric", "planner"))
    g.add_conditional_edges("planner", route_after("plan", "calibrate"))
    g.add_conditional_edges("calibrate", route_after("calibrate", "search_exec"))
    g.add_conditional_edges("search_exec", route_after("search", "dossier"))
    g.add_conditional_edges("dossier", route_after("dossier", "evaluator"))
    g.add_conditional_edges("evaluator", route_after("evaluate", "critic"))
    g.add_conditional_edges("critic", route_after("critic", "synthesis"))
    g.add_conditional_edges("synthesis", route_after("shortlist", "feedback"))
    g.add_conditional_edges("feedback", lambda state: END)

    app = g.compile()
    return app
