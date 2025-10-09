#!/bin/bash
echo "Тест обработки ошибок VFS"
cd nonexistent
ls invalid
vfs-info
exit