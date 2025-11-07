from aiogram import Router, types, F

router = Router(name="rejects")

# Глобальные “стоперы” на не-текст в любом состоянии:
@router.message(F.photo)
async def reject_photo(message: types.Message):
    await message.answer("Введите текст, пожалуйста.")

@router.message(F.video)
async def reject_video(message: types.Message):
    await message.answer("Введите текст, пожалуйста.")

@router.message(F.voice)
async def reject_voice(message: types.Message):
    await message.answer("Введите текст, пожалуйста.")

@router.message(F.document)
async def reject_document(message: types.Message):
    await message.answer("Введите текст, пожалуйста.")
