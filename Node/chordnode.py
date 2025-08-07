from flask import Flask, jsonify, request, redirect
from flask_cors import CORS 
import os

class ChordNode:
    def __init__(self, file_path, mbits=5):
        self.FT = []
        self.ports={}
        self.ID=1
        self.mbits=mbits
        self.modulus=1<<mbits
        with open(file_path, 'r') as file:
            try:
                self.FT= [int(line.strip()) for line in file]
                self.ID= self.FT[-1]
                self.PREV= self.FT[0]
            except ValueError:
                print(f"Invalid number: {ValueError}")
    
    def localsucc(self, origkey):
        key= origkey % self.modulus
        if self.inbetween(key,self.FT[0],self.ID):
            return self.ID
        elif self.inbetween(key,self.ID,self.FT[1]):
            return self.FT[1]
        for i in range(1,len(self.FT)-1):
            if self.inbetween(key,self.FT[i]-1,self.FT[i+1]):
                return self.FT[i]
        return self.FT[len(self.FT)-2] #last element
    
    def inbetween(self, key, lwb, upb):                                         #-
        if lwb <= upb:                                                            #-
            return lwb < key and key <= upb                                         #-
        else:                                                                     #- 
            return (lwb < key and key <= upb + self.modulus) or (lwb < key + self.modulus and key <= upb) 


app = Flask(__name__)
CORS(app)

chord_node = None

@app.route('/lookup/<int:key>', methods=['GET'])
def lookup_api(key):
    global chord_node
    
    try:
        if request.args.get('path'):
            path = request.args.get('path').split(',')
            path = list(map(int, path))
        else:
            path = None

        key = key % 32
        if path is None:
            path = []
        successor = chord_node.localSuccessorNode(key)
        path.append(chord_node.ID)
        
        if successor == chord_node.ID:
            formatted_path = " -> ".join(map(str, path))
            return jsonify({'key': successor, 'path': formatted_path})
        else:
            target_service_name = f"chord-node-service-{successor}"
            successor_address = f"http://{target_service_name}.default.svc.cluster.local:8080/lookup/{key}"
            path_str = ','.join(map(str, path))
            redirect_url = f"{successor_address}?path={path_str}"
            return redirect(redirect_url)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


def start_node_server(port=8080):
    global chord_node
    file_path = os.path.join("/data", os.environ['FINGER_TABLE_FILE'])
    chord_node = ChordNode(file_path)
    app.run(host='0.0.0.0', port=port)

def main():
    start_node_server()

if __name__ == "__main__":
    main()
            
            
            
