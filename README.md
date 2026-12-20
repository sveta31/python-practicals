# Практические работы по Python

Кукарцева Светлана Владиславовна. Двенадцать практических работ. Упражнения по ООП и «Симулятор фермера» объединены в одном ноутбуке (ПЗ № 1). Перед сдачей заполните поле «Группа» в тех блокнотах, где оно ещё пустое.

**Проект:** [Smart Beauty — Умная косметичка](https://sveta31.github.io/smart-beauty/)

| № | Работа | Блокнот |
|---|---|---|
| 1 | ООП: восемь заданий и «Симулятор фермера» | [oop_kukartseva.ipynb](oop/oop_kukartseva.ipynb) |
| 2 | Кросс-валидация и выбор регрессионной модели | [cross_validation_kukartseva.ipynb](cv/cross_validation_kukartseva.ipynb) |
| 3 | Регуляризация и кросс-валидация | [regularization_cv_kukartseva.ipynb](reg/regularization_cv_kukartseva.ipynb) |
| 4 | Логистическая регрессия и метрики классификации | [log_regr_kukartseva.ipynb](log/log_regr_kukartseva.ipynb) |
| 5 | Метод k ближайших соседей (KNN) | [knn_kukartseva.ipynb](knn/knn_kukartseva.ipynb) |
| 6 | Полиномиальная регрессия | [polynomial_regression_Kukartseva(2).ipynb](additional/polynomial_regression_Kukartseva%282%29.ipynb) |
| 7 | Масштабирование данных | [scaling_Kukartseva(2).ipynb](additional/scaling_Kukartseva%282%29.ipynb) |
| 8 | Метрики и нормы | [metrics_norms_Kukartseva(2).ipynb](additional/metrics_norms_Kukartseva%282%29.ipynb) |
| 9 | Линейная регрессия | [linear_regression_fam(2).ipynb](additional/linear_regression_fam%282%29.ipynb) |
| 10 | Предобработка данных Iris | [iris_task_completed (1).ipynb](additional/iris_task_completed%20%281%29.ipynb) |
| 11 | Базовые операции в pandas | [pandas_tasks_1_kukartseva.ipynb](pandas1/pandas_tasks_1_kukartseva.ipynb) |
| 12 | Базовый анализ агроданных в pandas | [pandas_tasks_2_kukartseva.ipynb](pandas2/pandas_tasks_2_kukartseva.ipynb) |

Блокноты 6–10 добавлены в папку additional без изменений и не запускались повторно. В работе по линейной регрессии в титульной ячейке оставлены поля Ф. И. О., группы и даты. Для предобработки Iris используется выполненный блокнот из папки additional; исходный шаблон не дублируется.

## Google Colab

1. Распакуйте архив. Откройте [Google Colab](https://colab.research.google.com/).
2. В меню **Файл → Загрузить блокнот** выберите нужный `.ipynb`; повторите для остальных работ. [Справка Colab](https://research.google.com/colaboratory/intl/ru/faq.html).
3. Заполните группу и выберите **Среда выполнения → Выполнить все**. Семь подготовленных блокнотов самостоятельны: загружать таблицы для них не нужно. Синтетические наборы генерируются, общедоступные учебные наборы загружаются из установленной библиотеки или уже встроены.
4. «Симулятор фермера» по умолчанию запускает демонстрацию без ввода. Для ручной игры измените `RUN_INTERACTIVE = False` на `True` в последней ячейке и запустите только её. Делайте это после обычного прогона и верните переключатель обратно перед повторным «Выполнить все».

## Локальный запуск

Для локального запусканоутбуков использован Python 3.12. Установка зависимостей: `python -m pip install -r requirements.txt`. Для интерактивного открытия нужен Jupyter или VS Code с поддержкой блокнотов. Для двух задач по ООП достаточно стандартной библиотеки; отдельно можно запустить `python oop/farmer_sim.py --demo` или `python oop/farmer_sim.py`. Тесты: `cd oop && python -m unittest -v test_oop`.
