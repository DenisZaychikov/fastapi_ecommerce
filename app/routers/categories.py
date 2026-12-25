from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, update

from app.schemas import Category as CategorySchema, CategoryCreate
from app.db_depends import get_db
from app.models.categories import Category as CategoryModel

router = APIRouter(
    prefix='/categories',
    tags=['categories']
)

@router.get('/', response_model=list[CategorySchema])
async def get_all_categories(db: Session = Depends(get_db)):
    '''
    Возвращает список всех категорий товаров.
    '''
    categories = db.scalars(
        select(CategoryModel).
        where(CategoryModel.is_active == True)
        ).all()
    return categories

@router.post('/', 
             response_model=CategorySchema,
             status_code=status.HTTP_201_CREATED)
async def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    '''
    Создаёт новую категорию.
    '''
    if category.parent_id is not None:
        stmt = select(CategoryModel).where(CategoryModel.id == category.parent_id,
                                           CategoryModel.is_active == True)
        parent = db.scalars(stmt).first()
        if parent is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Такой parent_id не найден')

    category_db = CategoryModel(**category.model_dump())
    db.add(category_db)
    db.commit()
    db.refresh(category_db)
    return category_db

@router.put('/{category_id}', response_model=CategorySchema, status_code=status.HTTP_200_OK)
async def update_category(category_id: int, 
                          category: CategoryCreate, 
                          db: Session = Depends(get_db)):
    '''
    Обновляет категорию по её ID.
    '''
    stmt = select(CategoryModel).where(CategoryModel.id == category_id, CategoryModel.is_active == True)
    db_category = db.scalars(stmt).first()
    if db_category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Category not found')
    if category.parent_id is not None:
        stmt = select(CategoryModel).where(CategoryModel.parent_id == category.parent_id,
                                           CategoryModel.is_active == True)
        parent = db.scalars(stmt).first()
        if parent is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Parent not found')

    db.execute(
        update(CategoryModel)
        .where(CategoryModel.id == category_id)
        .values(**category.model_dump())
    )
    db.commit()
    db.refresh(db_category)
    return db_category
    
@router.delete('/{category_id}', response_model=None, status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: int, db: Session = Depends(get_db)):
    '''
    Удаляет категорию по её ID.
    '''
    stmt = select(CategoryModel).where(CategoryModel.id == category_id, CategoryModel.is_active == True)
    category = db.scalars(stmt).first()
    if category is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Такая категория не найдена')
    category.is_active = False
    db.commit()


