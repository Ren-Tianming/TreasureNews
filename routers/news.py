from fastapi import APIRouter, Depends, Query, HTTPException
from crud import news
from sqlalchemy.ext.asyncio import AsyncSession
from config.database_config import get_db

# 创建APIRouter实例
# prefix 路由前缀（参照API接口文档）
# tags 分类 标签
router = APIRouter(prefix="/api/news", tags=["news"])

# 接口的实现流程
# 1.定义模块化路由 ➡️ API规范接口文档
# 2.定义模型类 ➡️ 参照数据库或数据库设计文档
# 3.在crud文件夹里创建文件，封装操作数据库的方法
# 4.在路由处理函数中调用crud封装好的方法，相应结果

@router.get("/categories")
async def get_news_categories(skip: int = 0, limit: int = 100, db:  AsyncSession = Depends(get_db)):
    # 获取数据库里的新闻分类 ➡️ 先定义模型类 ➡️ 封装查询数据库方法
    news_categories = await news.get_news_categories(db, skip, limit)

    return {
        "code": 200,
        "message": "获取新闻列表成功",
        "data": news_categories
    }

@router.get("/list")
async def get_news_list(
        category_id: int = Query(..., alias="categoryId"),
        page: int = 1,
        page_size: int = Query(10, le=100, alias="pagesSize"),
        db: AsyncSession = Depends(get_db)
    ):
    # 处理分页逻辑 ➡️ 查询分页列表 ➡️ 计算总量 ➡️ 计算还有更多 ➡️
    offset = (page - 1) * page_size
    news_list = await news.get_news_list(db, category_id, offset, page_size)
    total = await news.get_news_count(db, category_id)
    # (跳过的页数 + 当前列表里的数量) > 总量
    has_more =  (offset + len(news_list)) < total
    return {
        "code": 200,
        "message": "获取新闻列表成功",
        "data": {
            "list": news_list,
            "total": total,
            "hasMore": has_more
        }
    }

@router.get("/detail")
async def get_news_detail(
        news_id: int = Query(...,alias="id"),
        db: AsyncSession = Depends(get_db)
    ):
    # 获取新闻详情 + 浏览量+1 + 相关新闻

    news_detail = await news.get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")

    views_res = await news.increase_news_views(db, news_detail.id)
    if not views_res:
        raise HTTPException(status_code=404, detail="新闻不存在")

    related_news = await news.get_related_news(db, news_detail.id, news_detail.category_id)

    return {
        "code": 200,
        "message": "获取新闻详情成功",
        "data": {
            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "publishTime": news_detail.publish_time,
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
            "relatedNews": related_news
        }
    }