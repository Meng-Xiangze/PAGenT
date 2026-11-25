"""Ask the configured model to prioritize already-generated search states."""

import json

from .connection import api_settings
from .provider import invoke, progress_sink


_SYSTEM = """You prioritize the search queue of a polymer reaction generator.
Use only the research request, target, conditions, and candidate states provided.
If targets is present, the goal is every product in that list. A path is useful only when each one is satisfied in its own way: formed if it only has to appear, final if it must still be there at the end.
Select the most promising existing states for reaching that goal. Consider actual
bond changes, polymer connectivity, radicals, charge, oxygen and photon use when
relevant. A state that prepares a necessary reactive species can be worth pursuing
even if its structure is not yet closest to the target. Do not invent a reaction,
starting material or later intermediate. The candidates are alternatives, not
one combined mixture. Call rank_branches with up to three candidate numbers in
the order you would expand them, with a brief reason grounded in each candidate."""

_RANK_TOOL = {
    'type': 'function',
    'function': {
        'name': 'rank_branches',
        'description': 'Rank existing candidate states for the stated research goal.',
        'parameters': {
            'type': 'object',
            'properties': {
                'ranked': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'candidate': {'type': 'integer', 'minimum': 1},
                            'reason': {'type': 'string', 'maxLength': 300},
                        },
                        'required': ['candidate', 'reason'],
                        'additionalProperties': False,
                    },
                    'minItems': 1,
                    'maxItems': 3,
                }
            },
            'required': ['ranked'],
            'additionalProperties': False,
        },
    },
}


class GoalBranchSelector:
    """A model ranks snapshots; the search owns all structures and decisions."""

    def __init__(self, client=None, config=None, goal_text=None, language='zh'):
        self.client = client
        self.config = config
        self.goal_text = goal_text
        self.language = language
        self.selections = []
        self.calls = 0

    def __call__(self, goal, candidates):
        if not candidates:
            return []
        if self.client is None:
            from openai import OpenAI
            from .provider import model_client_kwargs
            self.config, key = api_settings()
            self.client = OpenAI(api_key=key, base_url=self.config['base_url'], **model_client_kwargs())
        numbered = [{**row, 'id': number} for number, row in enumerate(candidates, 1)]
        request = {'goal': goal, 'candidates': numbered}
        if self.goal_text:
            request['research_request'] = self.goal_text
        language_note = ' Use Chinese for the short reasons.' if self.language == 'zh' else ' Use English for the short reasons.'
        messages = [
            {'role': 'system', 'content': _SYSTEM + language_note},
            {'role': 'user', 'content': json.dumps(request, ensure_ascii=False)},
        ]
        self.calls += 1
        token = progress_sink.set(None)
        try:
            message, metadata = invoke(self.client, self.config, messages, [_RANK_TOOL])
        finally:
            progress_sink.reset(token)
        calls = [call for call in message.get('tool_calls', [])
                 if call['function']['name'] == 'rank_branches']
        if len(calls) == 1:
            payload = json.loads(calls[0]['function']['arguments'])
        elif not calls and message.get('content'):
            payload = json.loads(message['content'])
        else:
            raise ValueError('The model did not return a single branch ranking.')
        ranking = payload.get('ranked')
        if not isinstance(ranking, list) or not 1 <= len(ranking) <= 3:
            raise ValueError('The model must select one to three search candidates.')
        selected, seen = [], set()
        for item in ranking:
            number = item.get('candidate') if isinstance(item, dict) else None
            if type(number) is not int or not 1 <= number <= len(candidates):
                raise ValueError('The model selected a candidate outside the supplied list.')
            if number in seen:
                raise ValueError('The model selected the same candidate more than once.')
            seen.add(number)
            selected.append({'id': candidates[number - 1]['id'],
                             'reason': str(item.get('reason', ''))})
        saved = {'selected': selected, 'model': metadata.get('model'),
                 'usage': metadata.get('usage')}
        if metadata.get('response_model'):
            saved['response_model'] = metadata['response_model']
        self.selections.append(saved)
        return [item['id'] for item in selected]


def make_branch_selector(goal_text=None, *, client=None, config=None, language='zh'):
    """Use the same locally saved model and credentials as the research agent."""
    if client is not None and config is None:
        raise ValueError('Model settings are required with an injected client.')
    if language not in ('zh', 'en'):
        raise ValueError('language must be zh or en')
    return GoalBranchSelector(client, config, goal_text=goal_text, language=language)
