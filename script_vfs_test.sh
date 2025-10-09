# Тестирование VFS функциональности
echo "=== Тест vfs-info ==="
vfs-info

echo "=== Тест навигации ==="
ls
cd docs
ls
cd ..
cd level1
ls
cd level2
ls
cd level3
ls
cd ../../..  # Возврат в корень

echo "=== Тест ошибок ==="
cd nonexistent_folder
ls invalid_command

echo "=== Завершение ==="
exit