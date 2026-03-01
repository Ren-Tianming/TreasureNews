from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from models.news import Category, News


async def get_news_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_news_list(db: AsyncSession, category_id: int = 0, skip: int = 0, limit: int = 10):
    # 查询指定分类下所有新闻
    stat = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stat)
    return result.scalars().all()

async def get_news_count(db: AsyncSession, category_id: int):
    # 查询指定分类下新闻数量
    stat = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stat)
    return result.scalar_one() # 只能有一个结果，否则报错

async def get_news_detail(db: AsyncSession, new_id: int):
    stat = select(News).where(News.id == new_id)
    result = await db.execute(stat)
    return result.scalar_one_or_none()

async def increase_news_views(db: AsyncSession, news_id: int):
    stat = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stat)
    await db.commit()
    # 更新 ➡️ 检查数据库是否命中了数据 ➡️ 命中了返回True
    return result.rowcount > 0

async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):
    # order_by 排序 ➡️ 浏览量和发布时间
    stat = select(News).where(
        News.category_id == category_id,
        News.id != news_id
    ).order_by(
        News.views.desc(), # 默认升序，desc是降序
        News.publish_time.desc()
    ).limit(limit)

    result = await db.execute(stat)
    return result.scalars().all()
