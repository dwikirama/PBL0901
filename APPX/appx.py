from flask import Flask, render_template, request, redirect, url_for
import json, requests

app = Flask(__name__)

@app.route('/')
def masukkeindeks():
    try:
        alamatserver_ms1_dba = "http://localhost:5051/cars/"
        datas_dba = requests.get(alamatserver_ms1_dba)
        rows_dba = json.loads(datas_dba.text)
    except:
        rows_dba = [] 

    try:
        alamatserver_ms3_dbb = "http://localhost:5053/cars/"
        datas_dbb = requests.get(alamatserver_ms3_dbb)
        rows_dbb = json.loads(datas_dbb.text)
    except:
        rows_dbb = []

    return render_template('index.html', rows_dba=rows_dba, rows_dbb=rows_dbb)

@app.route('/ms1')
def ms1():
    servermana='MS1'
    alamatserver = "http://localhost:5051/cars/"
    try:
        datas = requests.get(alamatserver)
        rows = json.loads(datas.text)
    except:
        rows = []
    return render_template('indexms.html', rows=rows, servermana=servermana, DB='DB-A')

@app.route('/ms2')
def ms2():
    servermana='MS2'
    alamatserver = "http://localhost:5052/cars/"
    try:
        datas = requests.get(alamatserver)
        rows = json.loads(datas.text)
    except:
        rows = []
    return render_template('indexms.html', rows=rows, servermana=servermana, DB='DB-A')

@app.route('/ms3')
def ms3():
    servermana='MS3'
    alamatserver = "http://localhost:5053/cars/"
    try:
        datas = requests.get(alamatserver)
        rows = json.loads(datas.text)
    except:
        rows = []
    return render_template('indexms.html', rows=rows, servermana=servermana, DB='DB-B')

@app.route('/createcar/<ms>')
def createcar(ms):
    return render_template('createcar.html', servermana=ms)

@app.route('/createcarsave_ms1', methods=['POST'])
def createcarsave_ms1():
    return _send_create_request("http://localhost:5051/cars/", 'ms1')

@app.route('/createcarsave_ms2', methods=['POST'])
def createcarsave_ms2():
    return _send_create_request("http://localhost:5052/cars/", 'ms2')

@app.route('/createcarsave_ms3', methods=['POST'])
def createcarsave_ms3():
    return _send_create_request("http://localhost:5053/cars/", 'ms3')

def _send_create_request(url, redirect_endpoint):
    datacar = {
        "carname" : request.form['carName'],
        "carbrand" : request.form['carBrand'], 
        "carmodel" : request.form['carModel'],
        "carprice" : request.form['carPrice'],
        "description": "input from appx"
    }
    headers = {'Content-Type':'application/json'}
    requests.post(url, data=json.dumps(datacar), headers=headers)
    return redirect(url_for(redirect_endpoint))

@app.route('/readcar/<ms>')
def readcar(ms):
    if ms == 'MS1':
        url = "http://localhost:5051/cars/"
        db = 'DB-A'
    elif ms == 'MS2':
        url = "http://localhost:5052/cars/"
        db = 'DB-A'
    else:
        url = "http://localhost:5053/cars/"
        db = 'DB-B'
    
    try:
        datas = requests.get(url)
        rows = json.loads(datas.text)
    except:
        rows = []
        
    return render_template('readcar.html', rows=rows, servermana=ms, DB=db)

@app.route('/updatecar')
def updatecar():
    return render_template('updatecar.html')

@app.route('/updatecar_save', methods=['POST'])
def updatecar_save():
    id_car = request.form['id']
    target_ms = request.form['servermana'] 
    
    datacar = {
        "carname": request.form['carName'],
        "carbrand": request.form['carBrand'],
        "carmodel": request.form['carModel'],
        "carprice": request.form['carPrice'],
        "description": f"Updated via Appx on {target_ms}"
    }

    if target_ms == 'MS1':
        url = f"http://localhost:5051/cars/{id_car}"
    elif target_ms == 'MS2':
        url = f"http://localhost:5052/cars/{id_car}"
    else:
        url = f"http://localhost:5053/cars/{id_car}"

    headers = {'Content-Type': 'application/json'}
    try:
        requests.put(url, data=json.dumps(datacar), headers=headers)
    except Exception as e:
        return f"Gagal menghubungi server: {e}"

    if target_ms == 'MS1': return redirect(url_for('ms1'))
    elif target_ms == 'MS2': return redirect(url_for('ms2'))
    else: return redirect(url_for('ms3'))

@app.route('/searchcar')
def searchcar():
    return render_template('searchcar.html')

@app.route('/searchcar_result', methods=['POST'])
def searchcar_result():
    keyword = request.form['keyword']
    target_ms = request.form['servermana']
    
    if target_ms == 'MS1':
        url = f"http://localhost:5051/cars/search/{keyword}"
        db_label = 'DB-A'
    elif target_ms == 'MS2':
        url = f"http://localhost:5052/cars/search/{keyword}"
        db_label = 'DB-A'
    else:
        url = f"http://localhost:5053/cars/search/{keyword}"
        db_label = 'DB-B'

    try:
        response = requests.get(url)
        if response.status_code == 200:
            rows = json.loads(response.text)
        else:
            rows = []
    except:
        rows = [] 

    return render_template('readcar.html', rows=rows, servermana=f"{target_ms} (Search Result: {keyword})", DB=db_label)

@app.route('/deletecar')
def deletecar():
    return render_template('deletecar.html')

if __name__ == '__main__':
    app.run(
        host = '0.0.0.0',
        debug = True,
        port = 5000 
        )