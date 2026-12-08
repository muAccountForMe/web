from fastapi import APIRouter
from schemas import Client

router = APIRouter(  prefix = ""  )

@router.get( "/clients", response_model = list[ Client ] )
async def get_my_clients( ):
    """ list( my clients in db ) """
    import json
    with open( "/shared/db.json", "r" ) as f:db = json.load( f )
    clients = []
    for k,v in db.items():
        clients.append( {
            "username" : v["username"],
            "firstname" : v["first_name"],
            "lastname" : v["last_name"],
            "phone" : int(k),
            "photo" : None
        } )
    return clients
