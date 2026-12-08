from fastapi import APIRouter,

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
            "firstname" : v["firstname"],
            "lastname" : v["lastname"],
            "photo" : None
        } )
    return clients



@router.get( "/clients/{client_id}/chats", response_model = list[ CHat ] )
async def get_chats( client_id: str ):
    """ inf of chat """
    async with init_client( client_id ) as client:
        chats = await client.get_dialogs()
        out = []
        for i in chats:
            out.append( {
                "id" : i.id,
                "title" : i.title,
                "unread" : i.unread_count
            } )
        return out



@router.get( "/clients/{client_id}/chats/{chat_id}/mess", response_model = list[ Message ] )
async def get_chats( client_id: str, chat_id: int ):
    """ history """
    async with init_client( client_id ) as client:
        message = await client.get_messages( chat_id, limit = 999 )
        out = []
        for i in message:
            out.append( {
                "id" : i.id,
                "type" : #type
                "payload" : #pyload
            } )
        return out
