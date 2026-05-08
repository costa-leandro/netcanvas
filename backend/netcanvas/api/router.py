from fastapi import APIRouter

api_router = APIRouter()

# Modules register their routers here as they are implemented:
# from netcanvas.modules.identity.router import router as identity_router
# api_router.include_router(identity_router, prefix="/auth", tags=["auth"])
#
# from netcanvas.modules.cmdb.router import router as cmdb_router
# api_router.include_router(cmdb_router, prefix="/assets", tags=["cmdb"])
