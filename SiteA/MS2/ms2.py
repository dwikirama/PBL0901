from flask import Flask, jsonify, request
from peewee import *
from flask_restful import Resource, Api, reqparse 

app = Flask(__name__)
api = Api(app)

db = SqliteDatabase('../DB-A.db')

class BaseModel(Model):
    class Meta:
        database = db

class TBCarsWeb(BaseModel):
    carname = TextField()
    carbrand = TextField() 
    carmodel = TextField()
    carprice = TextField()
    description = TextField()

def create_tables():
    with db:
        db.create_tables([TBCarsWeb])

@app.route('/')
def masukkeindeks():
    return "MS2 Server Ready"

class CAR(Resource):
    def get(self):
        rows = TBCarsWeb.select()    
        datas=[]

        for row in rows:
            datas.append({
            'id':row.id,
            'carname':row.carname,
            'carbrand':row.carbrand,
            'carmodel':row.carmodel,
            'carprice':row.carprice,
            'description':row.description
        })
        return jsonify(datas)

    def post(self):
        parserData = reqparse.RequestParser()
        parserData.add_argument('carname')
        parserData.add_argument('carbrand')
        parserData.add_argument('carmodel')
        parserData.add_argument('carprice')
        parserData.add_argument('description')

        parserAmbilData = parserData.parse_args()

        fName = parserAmbilData.get('carname')
        fBrand = parserAmbilData.get('carbrand')
        fModel = parserAmbilData.get('carmodel')
        fPrice = parserAmbilData.get('carprice')
        fDescription = parserAmbilData.get('description')

        car_simpan = TBCarsWeb.create(
            carname = fName,
            carbrand = fBrand, 
            carmodel = fModel,
            carprice = fPrice,
            description = fDescription
            )

        rows = TBCarsWeb.select()    
        datas=[]
        for row in rows:
            datas.append({
                'id':row.id,
                'carname':row.carname,
                'carbrand':row.carbrand,
                'carmodel':row.carmodel,
                'carprice':row.carprice,
                'description':row.description
            })
        return jsonify(datas)
    
# KELAS UNTUK UPDATE & DELETE 
class SingleCar(Resource):
    def put(self, id):
        # Ambil data dari request
        json_data = request.get_json(force=True)
        
        # Melakukan Update menggunakan Peewee ORM
        try:
            query = TBCarsWeb.update(
                carname = json_data['carname'],
                carbrand = json_data['carbrand'],
                carmodel = json_data['carmodel'],
                carprice = json_data['carprice'],
                description = json_data['description']
            ).where(TBCarsWeb.id == id)
            query.execute()
            return jsonify({'status': 'success', 'message': f'Car ID {id} updated'})
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)})

#KELAS UNTUK SEARCH
class SearchCar(Resource):
    def get(self, query):
        # Mencari data yang mengandung kata kunci 
        rows = TBCarsWeb.select().where(
            (TBCarsWeb.carname.contains(query)) | 
            (TBCarsWeb.carbrand.contains(query))
        )
        datas = []
        for row in rows:
            datas.append({
                'id': row.id,
                'carname': row.carname,
                'carbrand': row.carbrand,
                'carmodel': row.carmodel,
                'carprice': row.carprice,
                'description': row.description
            })
        return jsonify(datas)

api.add_resource(SingleCar, '/cars/<int:id>')        # Untuk Update
api.add_resource(SearchCar, '/cars/search/<string:query>') # Untuk Search
api.add_resource(CAR, '/cars/', endpoint="cars/")


if __name__ == '__main__':
    create_tables()
    app.run(
        host = '0.0.0.0',
        debug = 'True',
        port=5052
        )