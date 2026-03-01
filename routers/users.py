from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config.database_config import get_db
from schemas.users import UserRequest
from crud import users
router = APIRouter(prefix="/api/users", tags=["users"])

@router.post("/register")
async def register(
        user_data: UserRequest,
        db: AsyncSession = Depends(get_db)
    ): # 传入用户信息和数据库依赖项
    # 注册逻辑： 验证用户是否存在 ➡️ 创建用户 ➡️生成Token ➡️ 返回相应结果
    existing_user = await users.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(status_code=400,detail="用户已经存在")

    user = await users.create_user(db, user_data)
    token = await users.create_token(db,user.id)

    return {
        "code": 200,
        "message": "注册成功",
        "data": {
            "token": token,
            "userinfo": {
                "id": user.id,
                "username": user.username,
                "bio": user.bio,
                "avatar": user.avatar
            }
        }
    }