"""
HTTP API Server for Mind Map - enables cloud access from any AI agent.

Run with: python -m mind_map.api.server
"""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from mind_map.brain.memory import BrainMemory
from mind_map.db.schema import init_schema
from mind_map.db.connection import init_db, DatabaseConfig
from mind_map.core.types import NodeType, EdgeType


# Initialize
config = DatabaseConfig.from_env()
init_db(config)
init_schema()
brain = BrainMemory()


class MindMapHandler(BaseHTTPRequestHandler):
    """HTTP handler for Mind Map API."""
    
    def _send_json(self, data: dict, status: int = 200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def _read_body(self) -> dict:
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode()
        return json.loads(body) if body else {}
    
    def do_OPTIONS(self):
        """Handle CORS preflight."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests."""
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)
        
        if path == '/health':
            self._send_json({'status': 'ok'})
        
        elif path == '/projects':
            projects = brain.list_projects()
            self._send_json({'projects': projects})
        
        elif path == '/features':
            project = params.get('project', [None])[0]
            if not project:
                self._send_json({'error': 'project required'}, 400)
                return
            features = brain.list_features(project)
            self._send_json({'features': features})
        
        elif path == '/think':
            query = params.get('query', [None])[0]
            project = params.get('project', [None])[0]
            top_k = int(params.get('top_k', [5])[0])
            
            if not query or not project:
                self._send_json({'error': 'query and project required'}, 400)
                return
            
            thought = brain.think(query, project, top_k)
            self._send_json({
                'query': thought.query,
                'project': thought.project_id,
                'memories': [
                    {
                        'id': node.id,
                        'content': node.content,
                        'type': node.node_type.value,
                        'feature': node.feature,
                        'file': node.file_ref,
                        'score': node.activation,
                    }
                    for node in thought.nodes
                ]
            })
        
        else:
            self._send_json({'error': 'not found'}, 404)
    
    def do_POST(self):
        """Handle POST requests."""
        path = urlparse(self.path).path
        
        if path == '/remember':
            body = self._read_body()
            
            content = body.get('content')
            project = body.get('project')
            
            if not content or not project:
                self._send_json({'error': 'content and project required'}, 400)
                return
            
            memory_id = brain.remember(
                content=content,
                project=project,
                feature=body.get('feature'),
                file=body.get('file'),
                node_type=NodeType(body.get('type', 'detail')),
            )
            
            self._send_json({'id': memory_id})
        
        elif path == '/connect':
            body = self._read_body()
            
            source_id = body.get('source_id')
            target_id = body.get('target_id')
            relationship = body.get('relationship')
            
            if not all([source_id, target_id, relationship]):
                self._send_json({'error': 'source_id, target_id, relationship required'}, 400)
                return
            
            brain.connect(source_id, target_id, EdgeType(relationship))
            self._send_json({'status': 'connected'})
        
        else:
            self._send_json({'error': 'not found'}, 404)
    
    def do_DELETE(self):
        """Handle DELETE requests."""
        path = urlparse(self.path).path
        
        if path.startswith('/memory/'):
            memory_id = path.split('/')[-1]
            deleted = brain.forget(memory_id)
            self._send_json({'deleted': deleted})
        else:
            self._send_json({'error': 'not found'}, 404)


def main(port: int = 8080):
    """Run the HTTP server."""
    server = HTTPServer(('0.0.0.0', port), MindMapHandler)
    print(f"🧠 Mind Map API running on http://0.0.0.0:{port}")
    print(f"   /health - Health check")
    print(f"   /think?query=X&project=Y - Recall memories")
    print(f"   /remember (POST) - Store memory")
    print(f"   /projects - List projects")
    server.serve_forever()


if __name__ == '__main__':
    main()
