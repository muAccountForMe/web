from scripts.init_client_seseion import context_client
from pathlib import Path
import aiofiles
import json

path_avatars = "/home/worker/avatars"

async def read ():
    async with aiofiles.open( f"{path_avatars}/avatars.json","r") as f:
         return json.loads( await f.read() )


async def write ( new ):
    old = await read()
    old.update( new )
    async with aiofiles.open( f"{path_avatars}/avatars.json","w") as f:
         await f.write( json.dumps( old, ensure_ascii = False, indent = 4 ) )


async def load_ava ( client_id, chat_id ):
    async with context_client( client_id ) as client:
        _ = await client.get_dialogs()
        entity = await client.get_entity( chat_id )

        resylt = await client.download_profile_photo( chat_id, file=f"{path_avatars}/{chat_id}" )
        if not resylt is None:
            await write( {chat_id : entity.photo.photo_id} )
            return True
        else:
            return False


async def inMem_ava ( chat_id ):
    return Path(f"{path_avatars}/{chat_id}.jpg").is_file()


async def isActual_ava ( client_id, chat_id ):
    async with context_client( client_id ) as client:
        _ = await client.get_dialogs()
        entity = await client.get_entity( chat_id )
        avatars = await read()
        return avatars[ str(chat_id) ] == entity.photo.photo_id

async def update_ava ( client_id, chat_id ):
    Path(f"{path_avatars}/{chat_id}.jpg").unlink()
    await load_ava(client_id, chat_id )

async def get_byte_avatar ( chat_id ):
    return Path(f"/home/worker/avatars/{chat_id}.jpg").read_bytes()
