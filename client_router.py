from fastapi import APIRouter, HTTPException, Response
from io import BytesIO
from schemas import Client, CHat
from Mmoduls.init_client_seseion import context_client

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
            "photo" : None,
            "id" : int(v["id"])
        } )
    return clients

@router.get( "/clients/{client_id}", response_model = list[ CHat ] )
async def get_chats( client_id: str ):
    async with context_client( client_id ) as client:
        chats = await client.get_dialogs()
        out = []
        for i in chats:
            out.append( {
                "id" : i.id,
                "title" : i.title,
                "unread" : i.unread_count
            } )
        return out

@router.get("/clients/{client_id}/download/avatar/{chat_id}")
async def get_avatar(client_id: int, chat_id: int):
    buffer = BytesIO()

    async with context_client(client_id) as client:
        result = await client.download_profile_photo(chat_id, file=buffer)

    if result is None:
        raise HTTPException(404, "avatar not found")

    return Response(content=buffer.getvalue(), media_type="image/jpeg")
