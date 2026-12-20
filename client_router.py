from fastapi import APIRouter, HTTPException, Response
from io import BytesIO
from schemas import Client, CHat
from scripts.init_client_seseion import context_client
from pathlib import Path
import aiofiles
import json
from moduls_avatar import *
router = APIRouter(  prefix = ""  )

@router.get( "/clients", response_model = list[ Client ] )
async def get_my_clients( ):
    """ list( my clients in db ) """
    import json
    with open( "/home/worker/db.json", "r" ) as f:db = json.load( f )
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
    if not( await inMem_ava( chat_id ) ):
        await load_ava( client_id, chat_id )

    else:
        if not( await isActual_ava ( client_id, chat_id )) :
           await update_ava ( client_id, chat_id )

    if await inMem_ava( chat_id ):
        content = await get_byte_avatar( chat_id )
    else:
        raise HTTPException(404, "avatar not found")

    if content is None:
        raise HTTPException(404, "avatar not found")

    return Response( content, media_type="image/jpeg")


