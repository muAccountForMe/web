from fastapi import APIRouter, HTTPException, Response
from io import BytesIO
from schemas import Client, CHat
from Mmoduls.init_client_seseion import context_client
from pathlib import Path
import aiofiles
import json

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

async def read ():
    async with aiofiles.open( "/home/worker/avatars/avatars.json","r") as f:
         return json.loads( await f.read() )


async def write ( new ):
    old = await read()
    old.update( new )
    async with aiofiles.open( "/home/worker/avatars/avatars.json","w") as f:
         await f.write( json.dumps( old, ensure_ascii = False, indent = 4 ) )


async def load_ava ( client_id, chat_id ):
    #from Mmoduls.init_client_seseion import context_client
    async with context_client( client_id ) as client:
        _ = await client.get_dialogs()
        entity = await client.get_entity( chat_id )

        resylt = await client.download_profile_photo( chat_id, file=f"/home/worker/avatars/{chat_id}" )
        if not resylt is None:
            await write( {chat_id : entity.photo.photo_id} )
            return True
        else:
            return False


async def inMem_ava ( chat_id ):
    return Path(f"/home/worker/avatars/{chat_id}.jpg").is_file()


async def isActual_ava ( client_id, chat_id ):
    #from Mmoduls.init_client_seseion import context_client
    async with context_client( client_id ) as client:
        _ = await client.get_dialogs()
        entity = await client.get_entity( chat_id )
        avatars = await read()
        return avatars[ str(chat_id) ] == entity.photo.photo_id

async def update_ava ( client_id, chat_id ):
    Path(f"/home/worker/avatars/{chat_id}.jpg").unlink()
    await load_ava(client_id, chat_id )


@router.get("/clients/{client_id}/download/avatar/{chat_id}")
async def get_avatar(client_id: int, chat_id: int):
    buffer = BytesIO()
    if not( await inMem_ava( chat_id ) ):
        await load_ava( client_id, chat_id )

    else:
        if not( await isActual_ava ( client_id, chat_id )) :
           await update_ava ( client_id, chat_id )

    if await inMem_ava( chat_id ):
        content = Path(f"/home/worker/avatars/{chat_id}.jpg").read_bytes()
    else:
        raise HTTPException(404, "avatar not found")

    if content is None:
        raise HTTPException(404, "avatar not found")

    return Response( content, media_type="image/jpeg")


