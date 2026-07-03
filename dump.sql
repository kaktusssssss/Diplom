--
-- PostgreSQL database dump
--

-- Dumped from database version 16.2
-- Dumped by pg_dump version 16.2

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: наименование_адреса_первозки; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."наименование_адреса_первозки" AS ENUM (
    'отправления',
    'назначения'
);


ALTER TYPE public."наименование_адреса_первозки" OWNER TO postgres;

--
-- Name: осуществляется_кем; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."осуществляется_кем" AS ENUM (
    'грузоперевозчиком',
    'грузоотправителем',
    'грузополучаталем'
);


ALTER TYPE public."осуществляется_кем" OWNER TO postgres;

--
-- Name: статус_заявки; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."статус_заявки" AS ENUM (
    'В обработке',
    'Завершена'
);


ALTER TYPE public."статус_заявки" OWNER TO postgres;

--
-- Name: статус_клиента; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."статус_клиента" AS ENUM (
    'новый',
    'потенциальный',
    'активный',
    'неактивный',
    'отказ'
);


ALTER TYPE public."статус_клиента" OWNER TO postgres;

--
-- Name: тип_да_нет; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."тип_да_нет" AS ENUM (
    'да',
    'нет'
);


ALTER TYPE public."тип_да_нет" OWNER TO postgres;

--
-- Name: тип_клиента_enum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."тип_клиента_enum" AS ENUM (
    'грузоотправитель',
    'грузополучатель',
    'оба'
);


ALTER TYPE public."тип_клиента_enum" OWNER TO postgres;

--
-- Name: тип_лица; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public."тип_лица" AS ENUM (
    'физическое',
    'юридическое'
);


ALTER TYPE public."тип_лица" OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: Адреса_компании; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Адреса_компании" (
    "id_адреса" integer NOT NULL,
    "id_типы_адреса" integer NOT NULL,
    "id_компания" integer NOT NULL,
    "id_улица" integer NOT NULL,
    "уточнение_адреса" character varying(20) NOT NULL
);


ALTER TABLE public."Адреса_компании" OWNER TO postgres;

--
-- Name: Адреса_компании_id_адреса_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Адреса_компании_id_адреса_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Адреса_компании_id_адреса_seq" OWNER TO postgres;

--
-- Name: Адреса_компании_id_адреса_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Адреса_компании_id_адреса_seq" OWNED BY public."Адреса_компании"."id_адреса";


--
-- Name: Адреса_лиц; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Адреса_лиц" (
    "id_адреса_лиц" integer NOT NULL,
    "id_типы_адреса" integer NOT NULL,
    "id_улица" integer NOT NULL,
    "id_лица" integer NOT NULL,
    "уточнение_адреса" character varying(20) NOT NULL
);


ALTER TABLE public."Адреса_лиц" OWNER TO postgres;

--
-- Name: Адреса_лиц_id_адреса_лиц_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Адреса_лиц_id_адреса_лиц_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Адреса_лиц_id_адреса_лиц_seq" OWNER TO postgres;

--
-- Name: Адреса_лиц_id_адреса_лиц_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Адреса_лиц_id_адреса_лиц_seq" OWNED BY public."Адреса_лиц"."id_адреса_лиц";


--
-- Name: Адреса_перевозки; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Адреса_перевозки" (
    "id_адреса_перевозки" integer NOT NULL,
    "id_улица" integer NOT NULL,
    "id_условия_перевозки" integer NOT NULL,
    "наименование" public."наименование_адреса_первозки" NOT NULL,
    "уточнение_адреса" character varying(20) NOT NULL
);


ALTER TABLE public."Адреса_перевозки" OWNER TO postgres;

--
-- Name: Адреса_перевозк_id_адреса_перево_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Адреса_перевозк_id_адреса_перево_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Адреса_перевозк_id_адреса_перево_seq" OWNER TO postgres;

--
-- Name: Адреса_перевозк_id_адреса_перево_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Адреса_перевозк_id_адреса_перево_seq" OWNED BY public."Адреса_перевозки"."id_адреса_перевозки";


--
-- Name: Акт_о_повреждении_груза; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Акт_о_повреждении_груза" (
    "id_акт_о_повреждении_груза" integer NOT NULL,
    "id_договор" integer NOT NULL,
    "описание_груза_по_факту" text NOT NULL,
    "сведения" text NOT NULL,
    "описание" text NOT NULL,
    "причины" text NOT NULL,
    "акт_экспертизы_составлен" public."тип_да_нет" NOT NULL,
    "сумма_претензий" numeric(10,2) NOT NULL,
    "дата_составления" date NOT NULL,
    CONSTRAINT "Акт_о_поврежден_сумма_претензи_check" CHECK (("сумма_претензий" > (0)::numeric))
);


ALTER TABLE public."Акт_о_повреждении_груза" OWNER TO postgres;

--
-- Name: Акт_о_поврежден_id_акт_о_поврежде_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Акт_о_поврежден_id_акт_о_поврежде_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Акт_о_поврежден_id_акт_о_поврежде_seq" OWNER TO postgres;

--
-- Name: Акт_о_поврежден_id_акт_о_поврежде_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Акт_о_поврежден_id_акт_о_поврежде_seq" OWNED BY public."Акт_о_повреждении_груза"."id_акт_о_повреждении_груза";


--
-- Name: Акт_об_оказании_услуг; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Акт_об_оказании_услуг" (
    "id_акт_об_оказании_услуг" integer NOT NULL,
    "id_договор" integer NOT NULL,
    "номер" integer NOT NULL,
    "дата" date NOT NULL
);


ALTER TABLE public."Акт_об_оказании_услуг" OWNER TO postgres;

--
-- Name: Акт_об_оказании__id_акт_об_оказани_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Акт_об_оказании__id_акт_об_оказани_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Акт_об_оказании__id_акт_об_оказани_seq" OWNER TO postgres;

--
-- Name: Акт_об_оказании__id_акт_об_оказани_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Акт_об_оказании__id_акт_об_оказани_seq" OWNED BY public."Акт_об_оказании_услуг"."id_акт_об_оказании_услуг";


--
-- Name: Груз; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Груз" (
    "id_груз" integer NOT NULL,
    "наименование_груза" text NOT NULL,
    "характеристики_груза" text NOT NULL,
    "единица_измерения" character varying(20) NOT NULL,
    "особые_свойства" text NOT NULL,
    "цена_за_единицу" numeric(10,2) NOT NULL,
    CONSTRAINT "Груз_цена_за_единицу_check" CHECK (("цена_за_единицу" > (0)::numeric))
);


ALTER TABLE public."Груз" OWNER TO postgres;

--
-- Name: Груз_id_груз_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Груз_id_груз_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Груз_id_груз_seq" OWNER TO postgres;

--
-- Name: Груз_id_груз_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Груз_id_груз_seq" OWNED BY public."Груз"."id_груз";


--
-- Name: Доверенность_на_грузоперевозку; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Доверенность_на_грузоперевозку" (
    "id_доверенность_на_грузоперевозку" integer NOT NULL,
    "id_улица" integer NOT NULL,
    "id_договор" integer NOT NULL,
    "место_составления" character varying(20) NOT NULL,
    "дата_составления" date NOT NULL,
    "срок" date NOT NULL,
    "окончание_срока" date NOT NULL
);


ALTER TABLE public."Доверенность_на_грузоперевозку" OWNER TO postgres;

--
-- Name: Доверенность_на_id_доверенность__seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Доверенность_на_id_доверенность__seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Доверенность_на_id_доверенность__seq" OWNER TO postgres;

--
-- Name: Доверенность_на_id_доверенность__seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Доверенность_на_id_доверенность__seq" OWNED BY public."Доверенность_на_грузоперевозку"."id_доверенность_на_грузоперевозку";


--
-- Name: Договор; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Договор" (
    "id_договор" integer NOT NULL,
    "id_компания" integer DEFAULT 1 NOT NULL,
    "номер" integer NOT NULL,
    "дата" date NOT NULL,
    "пункт_2_1_10" integer,
    "пункт_2_1_11" integer,
    "пункт_2_5_2" integer,
    "пункт_3_2" integer,
    "пункт_3_4" numeric(5,2),
    "пункт_3_5" integer,
    "пункт_3_9" integer,
    "пункт_4_2" integer,
    "пункт_4_4" integer,
    "пункт_5_3_пеня" numeric(5,2),
    "пункт_5_3_не_более" numeric(5,2),
    "пункт_5_4_пеня" numeric(5,2),
    "пункт_5_4_не_более" numeric(5,2),
    "пункт_8_1" date,
    "дата_подписания" date,
    CONSTRAINT "Договор_пункт_3_4_check" CHECK (("пункт_3_4" > (0)::numeric)),
    CONSTRAINT "Договор_пункт_5_3_не_более_check" CHECK (("пункт_5_3_не_более" > (0)::numeric)),
    CONSTRAINT "Договор_пункт_5_3_пеня_check" CHECK (("пункт_5_3_пеня" > (0)::numeric)),
    CONSTRAINT "Договор_пункт_5_4_не_более_check" CHECK (("пункт_5_4_не_более" > (0)::numeric)),
    CONSTRAINT "Договор_пункт_5_4_пеня_check" CHECK (("пункт_5_4_пеня" > (0)::numeric))
);


ALTER TABLE public."Договор" OWNER TO postgres;

--
-- Name: Договор_id_договор_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Договор_id_договор_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Договор_id_договор_seq" OWNER TO postgres;

--
-- Name: Договор_id_договор_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Договор_id_договор_seq" OWNED BY public."Договор"."id_договор";


--
-- Name: Должности; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Должности" (
    "id_должности" integer NOT NULL,
    "id_компания" integer NOT NULL,
    "наименование" character varying(255) NOT NULL,
    "отдел" integer
);


ALTER TABLE public."Должности" OWNER TO postgres;

--
-- Name: Должности_id_должности_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Должности_id_должности_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Должности_id_должности_seq" OWNER TO postgres;

--
-- Name: Должности_id_должности_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Должности_id_должности_seq" OWNED BY public."Должности"."id_должности";


--
-- Name: Заявка_на_грузоперевозку; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Заявка_на_грузоперевозку" (
    "id_заявка_на_грузоперевозку" integer NOT NULL,
    "id_договор" integer NOT NULL,
    "id_условия_перевозки" integer,
    "номер_заявки" integer,
    "номер_приложения" integer,
    "дата_подписания" date,
    "статус" public."статус_заявки" NOT NULL
);


ALTER TABLE public."Заявка_на_грузоперевозку" OWNER TO postgres;

--
-- Name: Заявка_на_грузо_id_заявка_на_груз_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Заявка_на_грузо_id_заявка_на_груз_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Заявка_на_грузо_id_заявка_на_груз_seq" OWNER TO postgres;

--
-- Name: Заявка_на_грузо_id_заявка_на_груз_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Заявка_на_грузо_id_заявка_на_груз_seq" OWNED BY public."Заявка_на_грузоперевозку"."id_заявка_на_грузоперевозку";


--
-- Name: Заявление_о_смене_транспорта_или_п; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Заявление_о_смене_транспорта_или_п" (
    "id_заявление_о_смене_транспорта_или" integer NOT NULL,
    "id_договор" integer NOT NULL,
    "id_типы_транспортных_средств" integer,
    "индексы" character varying(20) NOT NULL,
    "требуется_изменение_грузополучат" public."тип_да_нет" NOT NULL,
    "заказать_доставку" public."тип_да_нет" NOT NULL,
    "дата" date NOT NULL,
    "id_улица" integer,
    "уточнение_адреса" character varying(255)
);


ALTER TABLE public."Заявление_о_смене_транспорта_или_п" OWNER TO postgres;

--
-- Name: Заявление_о_сме_id_заявление_о_см_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Заявление_о_сме_id_заявление_о_см_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Заявление_о_сме_id_заявление_о_см_seq" OWNER TO postgres;

--
-- Name: Заявление_о_сме_id_заявление_о_см_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Заявление_о_сме_id_заявление_о_см_seq" OWNED BY public."Заявление_о_смене_транспорта_или_п"."id_заявление_о_смене_транспорта_или";


--
-- Name: Клиенты; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Клиенты" (
    "id_клиенты" integer NOT NULL,
    "id_договор" integer,
    "id_лица" integer NOT NULL,
    "тип_клиента" public."тип_клиента_enum",
    is_active boolean,
    "комментарий" text
);


ALTER TABLE public."Клиенты" OWNER TO postgres;

--
-- Name: Клиенты_id_клиенты_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Клиенты_id_клиенты_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Клиенты_id_клиенты_seq" OWNER TO postgres;

--
-- Name: Клиенты_id_клиенты_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Клиенты_id_клиенты_seq" OWNED BY public."Клиенты"."id_клиенты";


--
-- Name: Компания; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Компания" (
    "id_компания" integer NOT NULL,
    "огрн" character varying(20) NOT NULL,
    "банк" character varying(255) NOT NULL,
    "бик" character varying(20) NOT NULL,
    "номер_счета" character varying(20) NOT NULL
);


ALTER TABLE public."Компания" OWNER TO postgres;

--
-- Name: Компания_id_компания_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Компания_id_компания_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Компания_id_компания_seq" OWNER TO postgres;

--
-- Name: Компания_id_компания_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Компания_id_компания_seq" OWNED BY public."Компания"."id_компания";


--
-- Name: Лица; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Лица" (
    "id_лица" integer NOT NULL,
    "лицо" public."тип_лица",
    "фио" character varying(255) NOT NULL,
    "паспорт_серия_номер" character varying(20),
    "паспорт_дата" date,
    "паспорт_кем" character varying(255),
    "должность" character varying(45),
    "номер_телефона" character varying(20) NOT NULL,
    email character varying(255)
);


ALTER TABLE public."Лица" OWNER TO postgres;

--
-- Name: Лица_id_лица_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Лица_id_лица_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Лица_id_лица_seq" OWNER TO postgres;

--
-- Name: Лица_id_лица_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Лица_id_лица_seq" OWNED BY public."Лица"."id_лица";


--
-- Name: Материалы; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Материалы" (
    "id_материалы" integer NOT NULL,
    "id_типы_материалов" integer NOT NULL,
    "id_акт_о_повреждении_груза" integer NOT NULL,
    "материал" text NOT NULL
);


ALTER TABLE public."Материалы" OWNER TO postgres;

--
-- Name: Материалы_id_материалы_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Материалы_id_материалы_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Материалы_id_материалы_seq" OWNER TO postgres;

--
-- Name: Материалы_id_материалы_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Материалы_id_материалы_seq" OWNED BY public."Материалы"."id_материалы";


--
-- Name: Населенный_пункт; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Населенный_пункт" (
    "id_населенный_пункт" integer NOT NULL,
    "id_регион" integer NOT NULL,
    "наименование" character varying(255) NOT NULL
);


ALTER TABLE public."Населенный_пункт" OWNER TO postgres;

--
-- Name: Населенный_пунк_id_населенный_пу_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Населенный_пунк_id_населенный_пу_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Населенный_пунк_id_населенный_пу_seq" OWNER TO postgres;

--
-- Name: Населенный_пунк_id_населенный_пу_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Населенный_пунк_id_населенный_пу_seq" OWNED BY public."Населенный_пункт"."id_населенный_пункт";


--
-- Name: Новые_адреса; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Новые_адреса" (
    "id_новые_адреса" integer NOT NULL,
    "id_улица" integer NOT NULL,
    "id_заявление_о_смене_транспорта_или" integer NOT NULL,
    "наименование" public."наименование_адреса_первозки" NOT NULL,
    "уточнение_адреса" character varying(20) NOT NULL
);


ALTER TABLE public."Новые_адреса" OWNER TO postgres;

--
-- Name: Новые_адреса_id_новые_адреса_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Новые_адреса_id_новые_адреса_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Новые_адреса_id_новые_адреса_seq" OWNER TO postgres;

--
-- Name: Новые_адреса_id_новые_адреса_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Новые_адреса_id_новые_адреса_seq" OWNED BY public."Новые_адреса"."id_новые_адреса";


--
-- Name: Обращения; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Обращения" (
    "id_обращения" integer NOT NULL,
    "id_лица" integer,
    "дата_создания" timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    "дата_обновления" timestamp without time zone,
    "статус" public."статус_клиента",
    "комментарий" text,
    "id_менеджера" integer
);


ALTER TABLE public."Обращения" OWNER TO postgres;

--
-- Name: Обращения_id_обращения_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Обращения_id_обращения_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Обращения_id_обращения_seq" OWNER TO postgres;

--
-- Name: Обращения_id_обращения_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Обращения_id_обращения_seq" OWNED BY public."Обращения"."id_обращения";


--
-- Name: Ответственные_лица; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Ответственные_лица" (
    "id_ответственные_лица" integer NOT NULL,
    "id_счет" integer,
    "id_акт_о_повреждении_груза" integer,
    "id_доверенность_на_грузоперевозку" integer,
    "id_сотрудники" integer DEFAULT 12 NOT NULL
);


ALTER TABLE public."Ответственные_лица" OWNER TO postgres;

--
-- Name: Отдел; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Отдел" (
    "id_отдел" integer NOT NULL,
    "наименование" character varying(255) NOT NULL,
    "компания" integer
);


ALTER TABLE public."Отдел" OWNER TO postgres;

--
-- Name: Отственные_лица_id_отственные_ли_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Отственные_лица_id_отственные_ли_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Отственные_лица_id_отственные_ли_seq" OWNER TO postgres;

--
-- Name: Отственные_лица_id_отственные_ли_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Отственные_лица_id_отственные_ли_seq" OWNED BY public."Ответственные_лица"."id_ответственные_лица";


--
-- Name: Перечень_груза; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Перечень_груза" (
    "id_перечень_груза" integer NOT NULL,
    "номер" integer NOT NULL,
    "id_груз" integer NOT NULL,
    "id_заявка_на_грузоперевозку" integer NOT NULL,
    "вес_и_габариты" character varying(20) NOT NULL,
    "количество" integer NOT NULL,
    "сумма" numeric(10,2) NOT NULL,
    CONSTRAINT "Перечень_груза_сумма_check" CHECK (("сумма" > (0)::numeric))
);


ALTER TABLE public."Перечень_груза" OWNER TO postgres;

--
-- Name: Перечень_груза_id_перечень_груза_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Перечень_груза_id_перечень_груза_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Перечень_груза_id_перечень_груза_seq" OWNER TO postgres;

--
-- Name: Перечень_груза_id_перечень_груза_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Перечень_груза_id_перечень_груза_seq" OWNED BY public."Перечень_груза"."id_перечень_груза";


--
-- Name: Регион; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Регион" (
    "id_регион" integer NOT NULL,
    "наименование" character varying(255) NOT NULL
);


ALTER TABLE public."Регион" OWNER TO postgres;

--
-- Name: Регион_id_регион_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Регион_id_регион_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Регион_id_регион_seq" OWNER TO postgres;

--
-- Name: Регион_id_регион_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Регион_id_регион_seq" OWNED BY public."Регион"."id_регион";


--
-- Name: Реквизиты; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Реквизиты" (
    "id_реквизиты" integer NOT NULL,
    "id_компания" integer NOT NULL,
    "id_лица" integer,
    "наименование" character varying(255) NOT NULL,
    "инн" character varying(20) NOT NULL,
    "кпп" character varying(20) NOT NULL
);


ALTER TABLE public."Реквизиты" OWNER TO postgres;

--
-- Name: Реквизиты_id_реквизиты_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Реквизиты_id_реквизиты_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Реквизиты_id_реквизиты_seq" OWNER TO postgres;

--
-- Name: Реквизиты_id_реквизиты_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Реквизиты_id_реквизиты_seq" OWNED BY public."Реквизиты"."id_реквизиты";


--
-- Name: Сотрудники; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Сотрудники" (
    "id_сотрудники" integer NOT NULL,
    "id_должности" integer NOT NULL,
    "id_лица" integer NOT NULL,
    "Дата_приема" date
);


ALTER TABLE public."Сотрудники" OWNER TO postgres;

--
-- Name: Сотрудники_id_сотрудники_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Сотрудники_id_сотрудники_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Сотрудники_id_сотрудники_seq" OWNER TO postgres;

--
-- Name: Сотрудники_id_сотрудники_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Сотрудники_id_сотрудники_seq" OWNED BY public."Сотрудники"."id_сотрудники";


--
-- Name: Список_типов_транспортных_средств; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Список_типов_транспортных_средств" (
    "id_список_типов_транспортных_средс" integer NOT NULL,
    "id_типы_транспортных_средств" integer NOT NULL,
    "id_условия_перевозки" integer NOT NULL
);


ALTER TABLE public."Список_типов_транспортных_средств" OWNER TO postgres;

--
-- Name: Список_типов_тр_id_список_типов_т_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Список_типов_тр_id_список_типов_т_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Список_типов_тр_id_список_типов_т_seq" OWNER TO postgres;

--
-- Name: Список_типов_тр_id_список_типов_т_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Список_типов_тр_id_список_типов_т_seq" OWNED BY public."Список_типов_транспортных_средств"."id_список_типов_транспортных_средс";


--
-- Name: Счет; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Счет" (
    "id_счет" integer NOT NULL,
    "id_договор" integer NOT NULL,
    "номер" integer NOT NULL,
    "сумма" numeric(10,2) NOT NULL,
    "срок_оплаты" date NOT NULL,
    CONSTRAINT "Счет_сумма_check" CHECK (("сумма" > (0)::numeric))
);


ALTER TABLE public."Счет" OWNER TO postgres;

--
-- Name: Счет_id_счет_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Счет_id_счет_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Счет_id_счет_seq" OWNER TO postgres;

--
-- Name: Счет_id_счет_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Счет_id_счет_seq" OWNED BY public."Счет"."id_счет";


--
-- Name: Типы_адреса; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Типы_адреса" (
    "id_типы_адреса" integer NOT NULL,
    "тип" integer NOT NULL
);


ALTER TABLE public."Типы_адреса" OWNER TO postgres;

--
-- Name: Типы_адреса_id_типы_адреса_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Типы_адреса_id_типы_адреса_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Типы_адреса_id_типы_адреса_seq" OWNER TO postgres;

--
-- Name: Типы_адреса_id_типы_адреса_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Типы_адреса_id_типы_адреса_seq" OWNED BY public."Типы_адреса"."id_типы_адреса";


--
-- Name: Типы_материалов; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Типы_материалов" (
    "id_типы_материалов" integer NOT NULL,
    "наименование" character varying(45) NOT NULL
);


ALTER TABLE public."Типы_материалов" OWNER TO postgres;

--
-- Name: Типы_материалов_id_типы_материал_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Типы_материалов_id_типы_материал_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Типы_материалов_id_типы_материал_seq" OWNER TO postgres;

--
-- Name: Типы_материалов_id_типы_материал_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Типы_материалов_id_типы_материал_seq" OWNED BY public."Типы_материалов"."id_типы_материалов";


--
-- Name: Типы_транспортных_средств; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Типы_транспортных_средств" (
    "id_типы_транспортных_средств" integer NOT NULL,
    "наименование" character varying(45) NOT NULL
);


ALTER TABLE public."Типы_транспортных_средств" OWNER TO postgres;

--
-- Name: Типы_транспортн_id_типы_транспор_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Типы_транспортн_id_типы_транспор_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Типы_транспортн_id_типы_транспор_seq" OWNER TO postgres;

--
-- Name: Типы_транспортн_id_типы_транспор_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Типы_транспортн_id_типы_транспор_seq" OWNED BY public."Типы_транспортных_средств"."id_типы_транспортных_средств";


--
-- Name: Улица; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Улица" (
    "id_улица" integer NOT NULL,
    "id_населенный_пункт" integer NOT NULL,
    "наименование" character varying(255) NOT NULL
);


ALTER TABLE public."Улица" OWNER TO postgres;

--
-- Name: Улица_id_улица_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Улица_id_улица_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Улица_id_улица_seq" OWNER TO postgres;

--
-- Name: Улица_id_улица_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Улица_id_улица_seq" OWNED BY public."Улица"."id_улица";


--
-- Name: Условия_перевозки; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Условия_перевозки" (
    "id_условия_перевозки" integer NOT NULL,
    "дата_погрузки" date NOT NULL,
    "время_подачи_транспортного_средст" timestamp without time zone NOT NULL,
    "погрузка_с" date NOT NULL,
    "погрузка_по" date NOT NULL,
    "погрузка_осуществляется" public."осуществляется_кем" NOT NULL,
    "перевозка_с" date NOT NULL,
    "перевозка_по" date NOT NULL,
    "разгрузка_с" date NOT NULL,
    "разгрузка_по" date NOT NULL,
    "разгрузка_осуществляется" public."осуществляется_кем" NOT NULL,
    "срок_согласования" date NOT NULL,
    "примечания" text,
    CONSTRAINT "Условия_перевозки_check" CHECK (("погрузка_с" >= "дата_погрузки")),
    CONSTRAINT "Условия_перевозки_check1" CHECK (("погрузка_по" >= "погрузка_с")),
    CONSTRAINT "Условия_перевозки_check2" CHECK (("перевозка_с" >= "погрузка_по")),
    CONSTRAINT "Условия_перевозки_check3" CHECK (("перевозка_по" >= "перевозка_с")),
    CONSTRAINT "Условия_перевозки_check4" CHECK (("разгрузка_с" >= "перевозка_по")),
    CONSTRAINT "Условия_перевозки_check5" CHECK (("разгрузка_по" >= "разгрузка_с"))
);


ALTER TABLE public."Условия_перевозки" OWNER TO postgres;

--
-- Name: Условия_перевоз_id_условия_перев_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public."Условия_перевоз_id_условия_перев_seq"
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public."Условия_перевоз_id_условия_перев_seq" OWNER TO postgres;

--
-- Name: Условия_перевоз_id_условия_перев_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public."Условия_перевоз_id_условия_перев_seq" OWNED BY public."Условия_перевозки"."id_условия_перевозки";


--
-- Name: Адреса_компании id_адреса; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_компании" ALTER COLUMN "id_адреса" SET DEFAULT nextval('public."Адреса_компании_id_адреса_seq"'::regclass);


--
-- Name: Адреса_лиц id_адреса_лиц; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_лиц" ALTER COLUMN "id_адреса_лиц" SET DEFAULT nextval('public."Адреса_лиц_id_адреса_лиц_seq"'::regclass);


--
-- Name: Адреса_перевозки id_адреса_перевозки; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_перевозки" ALTER COLUMN "id_адреса_перевозки" SET DEFAULT nextval('public."Адреса_перевозк_id_адреса_перево_seq"'::regclass);


--
-- Name: Акт_о_повреждении_груза id_акт_о_повреждении_груза; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Акт_о_повреждении_груза" ALTER COLUMN "id_акт_о_повреждении_груза" SET DEFAULT nextval('public."Акт_о_поврежден_id_акт_о_поврежде_seq"'::regclass);


--
-- Name: Акт_об_оказании_услуг id_акт_об_оказании_услуг; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Акт_об_оказании_услуг" ALTER COLUMN "id_акт_об_оказании_услуг" SET DEFAULT nextval('public."Акт_об_оказании__id_акт_об_оказани_seq"'::regclass);


--
-- Name: Груз id_груз; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Груз" ALTER COLUMN "id_груз" SET DEFAULT nextval('public."Груз_id_груз_seq"'::regclass);


--
-- Name: Доверенность_на_грузоперевозку id_доверенность_на_грузоперевозку; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Доверенность_на_грузоперевозку" ALTER COLUMN "id_доверенность_на_грузоперевозку" SET DEFAULT nextval('public."Доверенность_на_id_доверенность__seq"'::regclass);


--
-- Name: Договор id_договор; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Договор" ALTER COLUMN "id_договор" SET DEFAULT nextval('public."Договор_id_договор_seq"'::regclass);


--
-- Name: Должности id_должности; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Должности" ALTER COLUMN "id_должности" SET DEFAULT nextval('public."Должности_id_должности_seq"'::regclass);


--
-- Name: Заявка_на_грузоперевозку id_заявка_на_грузоперевозку; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявка_на_грузоперевозку" ALTER COLUMN "id_заявка_на_грузоперевозку" SET DEFAULT nextval('public."Заявка_на_грузо_id_заявка_на_груз_seq"'::regclass);


--
-- Name: Заявление_о_смене_транспорта_или_п id_заявление_о_смене_транспорта_или; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявление_о_смене_транспорта_или_п" ALTER COLUMN "id_заявление_о_смене_транспорта_или" SET DEFAULT nextval('public."Заявление_о_сме_id_заявление_о_см_seq"'::regclass);


--
-- Name: Клиенты id_клиенты; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Клиенты" ALTER COLUMN "id_клиенты" SET DEFAULT nextval('public."Клиенты_id_клиенты_seq"'::regclass);


--
-- Name: Компания id_компания; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Компания" ALTER COLUMN "id_компания" SET DEFAULT nextval('public."Компания_id_компания_seq"'::regclass);


--
-- Name: Лица id_лица; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Лица" ALTER COLUMN "id_лица" SET DEFAULT nextval('public."Лица_id_лица_seq"'::regclass);


--
-- Name: Материалы id_материалы; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Материалы" ALTER COLUMN "id_материалы" SET DEFAULT nextval('public."Материалы_id_материалы_seq"'::regclass);


--
-- Name: Населенный_пункт id_населенный_пункт; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Населенный_пункт" ALTER COLUMN "id_населенный_пункт" SET DEFAULT nextval('public."Населенный_пунк_id_населенный_пу_seq"'::regclass);


--
-- Name: Новые_адреса id_новые_адреса; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Новые_адреса" ALTER COLUMN "id_новые_адреса" SET DEFAULT nextval('public."Новые_адреса_id_новые_адреса_seq"'::regclass);


--
-- Name: Обращения id_обращения; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Обращения" ALTER COLUMN "id_обращения" SET DEFAULT nextval('public."Обращения_id_обращения_seq"'::regclass);


--
-- Name: Ответственные_лица id_ответственные_лица; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Ответственные_лица" ALTER COLUMN "id_ответственные_лица" SET DEFAULT nextval('public."Отственные_лица_id_отственные_ли_seq"'::regclass);


--
-- Name: Перечень_груза id_перечень_груза; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Перечень_груза" ALTER COLUMN "id_перечень_груза" SET DEFAULT nextval('public."Перечень_груза_id_перечень_груза_seq"'::regclass);


--
-- Name: Перечень_груза номер; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Перечень_груза" ALTER COLUMN "номер" SET DEFAULT nextval('public."Перечень_груза_id_перечень_груза_seq"'::regclass);


--
-- Name: Регион id_регион; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Регион" ALTER COLUMN "id_регион" SET DEFAULT nextval('public."Регион_id_регион_seq"'::regclass);


--
-- Name: Реквизиты id_реквизиты; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Реквизиты" ALTER COLUMN "id_реквизиты" SET DEFAULT nextval('public."Реквизиты_id_реквизиты_seq"'::regclass);


--
-- Name: Сотрудники id_сотрудники; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Сотрудники" ALTER COLUMN "id_сотрудники" SET DEFAULT nextval('public."Сотрудники_id_сотрудники_seq"'::regclass);


--
-- Name: Список_типов_транспортных_средств id_список_типов_транспортных_средс; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Список_типов_транспортных_средств" ALTER COLUMN "id_список_типов_транспортных_средс" SET DEFAULT nextval('public."Список_типов_тр_id_список_типов_т_seq"'::regclass);


--
-- Name: Счет id_счет; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Счет" ALTER COLUMN "id_счет" SET DEFAULT nextval('public."Счет_id_счет_seq"'::regclass);


--
-- Name: Типы_адреса id_типы_адреса; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Типы_адреса" ALTER COLUMN "id_типы_адреса" SET DEFAULT nextval('public."Типы_адреса_id_типы_адреса_seq"'::regclass);


--
-- Name: Типы_материалов id_типы_материалов; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Типы_материалов" ALTER COLUMN "id_типы_материалов" SET DEFAULT nextval('public."Типы_материалов_id_типы_материал_seq"'::regclass);


--
-- Name: Типы_транспортных_средств id_типы_транспортных_средств; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Типы_транспортных_средств" ALTER COLUMN "id_типы_транспортных_средств" SET DEFAULT nextval('public."Типы_транспортн_id_типы_транспор_seq"'::regclass);


--
-- Name: Улица id_улица; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Улица" ALTER COLUMN "id_улица" SET DEFAULT nextval('public."Улица_id_улица_seq"'::regclass);


--
-- Name: Условия_перевозки id_условия_перевозки; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Условия_перевозки" ALTER COLUMN "id_условия_перевозки" SET DEFAULT nextval('public."Условия_перевоз_id_условия_перев_seq"'::regclass);


--
-- Data for Name: Адреса_компании; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Адреса_компании" ("id_адреса", "id_типы_адреса", "id_компания", "id_улица", "уточнение_адреса") FROM stdin;
\.


--
-- Data for Name: Адреса_лиц; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Адреса_лиц" ("id_адреса_лиц", "id_типы_адреса", "id_улица", "id_лица", "уточнение_адреса") FROM stdin;
\.


--
-- Data for Name: Адреса_перевозки; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Адреса_перевозки" ("id_адреса_перевозки", "id_улица", "id_условия_перевозки", "наименование", "уточнение_адреса") FROM stdin;
1	2	2	отправления	д.15
2	29	2	назначения	д. 125, кв. 77
3	2	6	отправления	д.15
4	29	6	назначения	д. 125, кв. 77
\.


--
-- Data for Name: Акт_о_повреждении_груза; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Акт_о_повреждении_груза" ("id_акт_о_повреждении_груза", "id_договор", "описание_груза_по_факту", "сведения", "описание", "причины", "акт_экспертизы_составлен", "сумма_претензий", "дата_составления") FROM stdin;
1	10	факт факт	сведения тут	очень все плохо	неизвестно	да	10000.00	2026-04-22
\.


--
-- Data for Name: Акт_об_оказании_услуг; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Акт_об_оказании_услуг" ("id_акт_об_оказании_услуг", "id_договор", "номер", "дата") FROM stdin;
1	1	1111	2026-04-21
2	2	1002	2026-03-29
\.


--
-- Data for Name: Груз; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Груз" ("id_груз", "наименование_груза", "характеристики_груза", "единица_измерения", "особые_свойства", "цена_за_единицу") FROM stdin;
1	111	лал	шт	лала	10.00
2	111	лал	шт	лала	10.00
3	хехе	хехехе	мл	хее	11.00
4	111	лал	шт	лала	11.00
5	222	хех	шт	хехе	10.00
6	111	лал	шт	лала	11.00
7	111	лал	шт	лала	11.00
8	111	лал	шт	лала	11.00
9	111	лал	шт	лала	11.00
10	111	лал	шт	лала	11.00
11	111	лал	шт	лала	11.00
12	111	лал	шт	лала	11.00
13	111	лал	шт	лала	11.00
14	111	лал	шт	лала	11.00
15	111	лал	шт	лала	11.00
16	222	хех	шт	хехе	1.00
17	111	лал	шт	лала	11.00
18	222	хех	шт	хехе	1.00
19	333	2	шт	3	3.00
20	111	лал	шт	лала	11.00
21	222	хех	шт	хехе	1.00
22	333	2	шт	3	3.00
23	111	лал	шт	лала	11.00
24	222	хех	шт	хехе	1.00
25	333	2	шт	3	3.00
26	111	лал	шт	лала	11.00
27	222	хех	шт	хехе	1.00
28	333	2	шт	3	3.00
29	111	лал	шт	лала	11.00
30	222	хех	шт	хехе	1.00
31	333	2	шт	3	3.00
32	44	4	шь	4	44.00
49	111	лал	шт	лала	11.00
50	222	хех	шт	хехе	1.00
51	333	2	шт	3	3.00
52	44	4	шь	4	44.00
53	111	лал	шт	лала	11.00
54	222	хех	шт	хехе	1.00
55	333	2	шт	3	3.00
56	44	4	шь	4	44.00
57	111	лал	шт	лала	11.00
58	222	хех	шт	хехе	10.00
59	111	лал	шт	лала	11.00
60	222	хех	шт	хехе	10.00
61	111	лал	шт	лала	11.00
62	222	хех	шт	хехе	10.00
\.


--
-- Data for Name: Доверенность_на_грузоперевозку; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Доверенность_на_грузоперевозку" ("id_доверенность_на_грузоперевозку", "id_улица", "id_договор", "место_составления", "дата_составления", "срок", "окончание_срока") FROM stdin;
\.


--
-- Data for Name: Договор; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Договор" ("id_договор", "id_компания", "номер", "дата", "пункт_2_1_10", "пункт_2_1_11", "пункт_2_5_2", "пункт_3_2", "пункт_3_4", "пункт_3_5", "пункт_3_9", "пункт_4_2", "пункт_4_4", "пункт_5_3_пеня", "пункт_5_3_не_более", "пункт_5_4_пеня", "пункт_5_4_не_более", "пункт_8_1", "дата_подписания") FROM stdin;
1	1	1001	2024-01-15	5	10	30	2	30.00	1	3	3	5	0.10	10.00	0.05	5.00	2025-12-31	2024-01-15
2	1	1002	2024-02-20	7	14	30	3	50.00	2	5	5	10	0.15	15.00	0.10	10.00	2025-06-30	2024-02-20
3	1	1003	2024-03-10	10	5	45	1	20.00	3	7	2	7	0.20	20.00	0.15	15.00	2024-12-31	2024-03-12
5	1	1005	2024-05-18	8	20	30	5	25.00	2	10	7	15	0.08	8.00	0.03	3.00	2025-03-31	2024-05-20
6	1	1010	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
7	1	1010	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
8	1	1010	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
9	1	1010	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
10	1	1010	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
11	1	1010	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
12	1	1011	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
13	1	1011	2026-03-29	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
14	1	1011	2026-03-30	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
15	1	1012	2026-03-30	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
4	1	1004	2024-04-05	5	15	60	2	40.00	1	3	4	5	0.12	12.00	0.07	7.00	2026-12-31	2024-04-05
20	1	1111	2026-04-04	3	7	3	3	50.00	3	5	10	10	0.50	0.50	0.50	0.50	2028-04-04	2026-04-04
21	1	1012	2026-04-11	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
22	1	1	2026-04-13	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
23	1	50	2026-04-13	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
24	1	1030	2026-04-17	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N	\N
\.


--
-- Data for Name: Должности; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Должности" ("id_должности", "id_компания", "наименование", "отдел") FROM stdin;
1	1	Менеджер по работе с клиентами	3
2	1	Диспетчер	1
3	1	Водитель-экспедитор	4
4	1	Кладовщик	2
5	1	Оператор склада	2
6	1	Менеджер по логистике	1
7	1	Координатор перевозок	1
8	1	Директор	5
\.


--
-- Data for Name: Заявка_на_грузоперевозку; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Заявка_на_грузоперевозку" ("id_заявка_на_грузоперевозку", "id_договор", "id_условия_перевозки", "номер_заявки", "номер_приложения", "дата_подписания", "статус") FROM stdin;
3	3	3	1003	3003	2024-03-10	Завершена
1	1	1	1001	3001	2024-01-15	Завершена
9	15	\N	\N	\N	2026-03-30	В обработке
2	2	2	1002	3002	2024-02-20	Завершена
11	22	\N	\N	\N	2026-04-13	В обработке
12	23	\N	\N	\N	2026-04-13	В обработке
13	24	\N	\N	\N	2026-04-17	В обработке
10	21	6	\N	\N	2026-04-11	В обработке
\.


--
-- Data for Name: Заявление_о_смене_транспорта_или_п; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Заявление_о_смене_транспорта_или_п" ("id_заявление_о_смене_транспорта_или", "id_договор", "id_типы_транспортных_средств", "индексы", "требуется_изменение_грузополучат", "заказать_доставку", "дата", "id_улица", "уточнение_адреса") FROM stdin;
2	3	4	3	нет	да	2026-04-17	31	д. 177
\.


--
-- Data for Name: Клиенты; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Клиенты" ("id_клиенты", "id_договор", "id_лица", "тип_клиента", is_active, "комментарий") FROM stdin;
1	1	4	\N	\N	\N
2	2	3	\N	\N	\N
3	3	5	\N	\N	\N
5	4	12	\N	\N	\N
6	5	18	\N	\N	\N
13	15	20	\N	t	\N
12	20	20	\N	t	\N
14	21	20	\N	t	\N
15	22	4	\N	t	\N
16	23	4	\N	t	\N
17	24	20	\N	t	\N
\.


--
-- Data for Name: Компания; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Компания" ("id_компания", "огрн", "банк", "бик", "номер_счета") FROM stdin;
1	1234567890123	ПАО Сбербанк	044525225	40802810123456789012
\.


--
-- Data for Name: Лица; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Лица" ("id_лица", "лицо", "фио", "паспорт_серия_номер", "паспорт_дата", "паспорт_кем", "должность", "номер_телефона", email) FROM stdin;
2	физическое	Петрова Анна Сергеевна	4511 654321	2019-08-20	ОУФМС России по г. Санкт-Петербургу	\N	+7 (812) 987-65-43	petrova@example.com
33	\N	Калугина Варвара Яновна	\N	\N	\N	\N	+79535966046	\N
3	физическое	Сидоров Алексей Петрович	4520 999999	2021-12-01	ОУФМС России по г. Екатеринбургу	\N	+7 (343) 999-99-99	alexey.sidorov.new@example.com
4	физическое	Кузнецов Дмитрий Владимирович	4505 998877	2017-03-22	ОУФМС России по г. Новосибирску	Директор по логистике	+7 (383) 111-22-33	compcomp@company1.ru
5	физическое	Смирнова Ольга Андреевна	4512 445566	2019-12-05	ОУФМС России по г. Казани	Директор	+7 (843) 777-88-99	compc@company2.ru
6	физическое	Козлова Марина Викторовна	4521 334455	2022-02-14	ОУФМС России по г. Нижнему Новгороду	\N	+7 (831) 222-33-44	kozlova@example.com
7	физическое	Николаев Андрей Олегович	4518 556677	2021-07-30	ОУФМС России по г. Самаре	\N	+7 (846) 333-44-55	nikolaev@example.com
8	физическое	Волкова Екатерина Дмитриевна	4515 778899	2023-01-10	ОУФМС России по г. Ростову-на-Дону	\N	+7 (863) 444-55-66	volkova@example.com
12	\N	Абдул Даб Даб	\N	\N	\N	\N	7777777	\N
13	физическое	aaaaa	1111	1999-01-15	d d d	Менеджер по работе с клиентами	111111	ssls@ee
14	физическое	Петр П П	111	2000-02-15	ляляля	Диспетчер	19199191	ttt@tttt
15	физическое	ВВВВ В ВВ	123	1999-02-15	wwww	Кладовщик	49587240	jsjsj@kak
18	\N	Алладин Ал А	\N	\N	\N	\N	222	\N
19	физическое	ззззз	222123	1989-02-15	wwww	Оператор склада	3444232	222jsjsj@kak
22	\N	апсхи	\N	\N	\N	\N	666	\N
23	\N	цццц	\N	\N	\N	\N	09875	\N
24	\N	укеей ккк	\N	\N	\N	\N	4522332	\N
25	\N	vfaer;v;geqr	\N	\N	\N	\N	3232	\N
1	физическое	Иванов Иван Иванович	4510 123456	2018-05-15	ОУФМС России по г. Москве	Менеджер по работе с клиентами	+7 (495) 123-45-67	ivanov@example.com
26	\N	никита олегович	\N	\N	\N	\N	1234567	\N
20	физическое	Синицин Данил Евгеньевич	\N	\N	\N	\N	89234567812	\N
27	физическое	Лебедев Степан Германович	1432 934433	1999-09-10	ОУФМС России по г. Москва	Директор	+7 (923) 456-09-11	lebedevst@gmail.com
16	физическое	Новиков Ярослав Викторович	222123	1989-02-15	wwww	Менеджер по работе с клиентами	+7 (989) 699-75-94	222jsjsj@kak
17	физическое	Миронов Михаил Иванович	222123	1989-02-15	wwww	Водитель-экспедитор	+7 (983) 248-02-78	211212jsjsj@kak
28	\N	Парфенов Павел Маркович	\N	\N	\N	\N	+7 (939) 831-57-15	\N
29	физическое	Андреев Степан Степанович	1111	\N	11	Водитель-экспедитор	+7 (970) 382-11-21	anreed@mail.ru
30	физическое	Сергеев Артём Александрович	e	\N	e	Координатор перевозок	+7 (919) 184-01-05	sergevaa@gmail.ru
31	физическое	Филатов Артём Артёмович	d	\N	d	Кладовщик	+7 (913) 529-48-97	filfil@mail.ru
32	физическое	Корнеева Ариана Демидовна	c	\N	c	Менеджер по работе с клиентами	+7 (942) 353-25-42	corcorcor@gmail.com
\.


--
-- Data for Name: Материалы; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Материалы" ("id_материалы", "id_типы_материалов", "id_акт_о_повреждении_груза", "материал") FROM stdin;
3	1	1	айайай
4	6	1	айай2
\.


--
-- Data for Name: Населенный_пункт; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Населенный_пункт" ("id_населенный_пункт", "id_регион", "наименование") FROM stdin;
1	1	Москва
2	1	Химки
3	1	Красногорск
4	2	Санкт-Петербург
5	2	Всеволожск
6	2	Гатчина
7	3	Краснодар
8	3	Новороссийск
9	3	Сочи
10	4	Екатеринбург
11	4	Нижний Тагил
12	5	Новосибирск
13	5	Бердск
14	6	Барнаул
\.


--
-- Data for Name: Новые_адреса; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Новые_адреса" ("id_новые_адреса", "id_улица", "id_заявление_о_смене_транспорта_или", "наименование", "уточнение_адреса") FROM stdin;
3	30	2	назначения	д. 122
\.


--
-- Data for Name: Обращения; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Обращения" ("id_обращения", "id_лица", "дата_создания", "дата_обновления", "статус", "комментарий", "id_менеджера") FROM stdin;
2	23	2026-03-06 21:44:47.465249	\N	новый	\N	\N
3	24	2026-03-06 21:44:58.761559	\N	новый	\N	\N
4	25	2026-03-17 13:09:27.896389	2026-03-17 13:09:55.108095	отказ	\N	\N
5	25	2026-03-18 12:55:56.213059	2026-03-18 12:56:40.292244	потенциальный	\N	\N
6	26	2026-03-26 18:46:48.017211	\N	новый	\N	\N
1	22	2026-03-06 21:32:04.219826	2026-04-02 18:38:55.086633	потенциальный	\N	\N
7	28	2026-04-22 14:10:59.178708	\N	новый	\N	\N
8	33	2026-05-04 16:38:41.247148	2026-05-04 16:40:21.199722	активный	\N	\N
9	28	2026-06-20 21:31:23.466711	\N	новый	\N	\N
10	28	2026-06-20 21:40:32.825474	\N	новый	\N	\N
11	28	2026-06-20 21:44:15.012576	\N	новый	\N	\N
12	28	2026-06-20 21:47:19.176899	\N	новый	\N	\N
13	28	2026-06-20 21:55:05.425819	\N	новый	\N	\N
14	28	2026-06-20 21:56:02.814568	\N	новый	\N	\N
15	28	2026-06-20 21:58:36.075855	\N	новый	\N	\N
16	28	2026-06-20 22:02:22.87736	\N	новый	\N	\N
\.


--
-- Data for Name: Ответственные_лица; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Ответственные_лица" ("id_ответственные_лица", "id_счет", "id_акт_о_повреждении_груза", "id_доверенность_на_грузоперевозку", "id_сотрудники") FROM stdin;
1	6	\N	\N	12
2	7	\N	\N	12
3	8	\N	\N	12
4	9	\N	\N	12
5	10	\N	\N	12
6	11	\N	\N	12
7	12	\N	\N	12
\.


--
-- Data for Name: Отдел; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Отдел" ("id_отдел", "наименование", "компания") FROM stdin;
1	Отдел логистики	1
2	Складской отдел	1
3	Отдел клиентского сервиса	1
4	Транспортный отдел	1
5	Административный отдел	1
\.


--
-- Data for Name: Перечень_груза; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Перечень_груза" ("id_перечень_груза", "номер", "id_груз", "id_заявка_на_грузоперевозку", "вес_и_габариты", "количество", "сумма") FROM stdin;
125	126	61	10	1кг 22х21х20	10	110.00
127	128	62	10	10 10	10	100.00
109	110	53	1	1 22	10	110.00
111	112	54	1	1 1	1	11.00
113	114	55	1	33 3	3	333.00
115	116	56	1	4	4	4.00
\.


--
-- Data for Name: Регион; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Регион" ("id_регион", "наименование") FROM stdin;
1	Московская область
2	Ленинградская область
3	Краснодарский край
4	Свердловская область
5	Новосибирская область
6	Алтайский край
\.


--
-- Data for Name: Реквизиты; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Реквизиты" ("id_реквизиты", "id_компания", "id_лица", "наименование", "инн", "кпп") FROM stdin;
\.


--
-- Data for Name: Сотрудники; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Сотрудники" ("id_сотрудники", "id_должности", "id_лица", "Дата_приема") FROM stdin;
1	1	1	2020-06-14
12	8	27	2026-04-02
9	1	16	2026-02-21
10	3	17	2026-02-21
13	3	29	2026-05-04
14	7	30	2026-05-04
15	4	31	2026-05-04
16	1	32	2026-05-04
\.


--
-- Data for Name: Список_типов_транспортных_средств; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Список_типов_транспортных_средств" ("id_список_типов_транспортных_средс", "id_типы_транспортных_средств", "id_условия_перевозки") FROM stdin;
7	8	3
8	9	3
9	11	3
10	10	3
11	6	4
12	8	4
13	11	4
14	9	4
15	4	5
16	7	5
17	13	5
18	9	5
21	4	1
22	5	1
23	3	1
28	4	2
29	7	2
30	13	2
32	4	6
\.


--
-- Data for Name: Счет; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Счет" ("id_счет", "id_договор", "номер", "сумма", "срок_оплаты") FROM stdin;
1	1	1	30000.00	2024-09-10
2	2	2	20000.00	2024-09-10
6	2	6	10200.00	2026-04-20
7	2	7	3500.00	2026-04-12
8	2	8	15000.00	2026-04-10
9	1	9	15000.00	2026-04-10
10	2	10	10100.00	2026-04-10
11	2	11	50500.00	2026-04-10
12	2	12	100000.00	2026-04-10
\.


--
-- Data for Name: Типы_адреса; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Типы_адреса" ("id_типы_адреса", "тип") FROM stdin;
\.


--
-- Data for Name: Типы_материалов; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Типы_материалов" ("id_типы_материалов", "наименование") FROM stdin;
1	Упаковка/Тара
2	Пломбы/Запорные устройства
3	Маркировка/Идентификация
4	Груз/Товар
5	Сопроводительные документы
6	Фото/Видеоматериалы
7	Сертификаты/Разрешения
8	Прочие материалы
\.


--
-- Data for Name: Типы_транспортных_средств; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Типы_транспортных_средств" ("id_типы_транспортных_средств", "наименование") FROM stdin;
1	Легковой автомобиль (универсал)
2	Легковой автомобиль (микроавтобус)
3	Газель 1.5 тонны (тент)
4	Газель 1.5 тонны (рефрижератор)
5	Газель 3 тонны (бортовая)
6	Фура 10 тонн (тент)
7	Фура 20 тонн (рефрижератор)
8	Фура 40 тонн (еврофура)
9	Контейнеровоз (морской)
10	Сухогруз (речной)
11	ЖД платформа (контейнерная)
12	ЖД вагон (крытый)
13	ЖД вагон (рефрижераторный)
\.


--
-- Data for Name: Улица; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Улица" ("id_улица", "id_населенный_пункт", "наименование") FROM stdin;
1	1	ул. Тверская
2	1	ул. Ленинский проспект
3	1	ул. Профсоюзная
4	2	ул. Ленинградская
5	2	ул. Маяковского
6	3	ул. Ленина
7	3	ул. Речная
8	4	Невский проспект
9	4	ул. Садовая
10	4	Лиговский проспект
11	5	ул. Московская
12	5	ул. Ленинградская
13	6	ул. Красная
14	6	ул. Чкалова
15	7	ул. Красная
16	7	ул. Северная
17	8	ул. Советов
18	8	ул. Новороссийская
19	9	ул. Курортный проспект
20	9	ул. Навагинская
21	10	ул. Ленина
22	10	пр. Ленина
23	11	ул. Металлургов
24	11	ул. Окунева
25	12	ул. Красный проспект
26	12	ул. Советская
27	13	ул. Ленина
28	13	ул. Горького
29	14	ул. Малахова
30	14	пр. Красноармейский
31	14	Малахова
\.


--
-- Data for Name: Условия_перевозки; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public."Условия_перевозки" ("id_условия_перевозки", "дата_погрузки", "время_подачи_транспортного_средст", "погрузка_с", "погрузка_по", "погрузка_осуществляется", "перевозка_с", "перевозка_по", "разгрузка_с", "разгрузка_по", "разгрузка_осуществляется", "срок_согласования", "примечания") FROM stdin;
3	2024-03-15	2024-03-15 10:00:00	2024-03-15	2024-03-15	грузоперевозчиком	2024-03-16	2024-03-18	2024-03-18	2024-03-18	грузоперевозчиком	2024-03-10	Крупногабаритный груз, требуется спецтехника
4	2024-04-10	2024-04-10 07:00:00	2024-04-10	2024-04-10	грузоперевозчиком	2024-04-10	2024-04-12	2024-04-12	2024-04-12	грузоперевозчиком	2024-04-08	Опасный груз (класс 3), специальные требования
5	2024-05-20	2024-05-20 14:00:00	2024-05-20	2024-05-20	грузоперевозчиком	2024-05-21	2024-05-23	2024-05-23	2024-05-23	грузоперевозчиком	2024-05-17	Скоропортящийся груз, рефрижератор -18°C
1	2024-01-20	2024-01-20 09:00:00	2024-01-20	2024-01-20	грузоперевозчиком	2024-01-20	2024-01-22	2024-01-22	2024-01-22	грузоперевозчиком	2024-01-18	Обычный груз, без особых условий
2	2024-02-25	2024-02-25 08:00:00	2024-02-25	2024-02-25	грузоперевозчиком	2024-02-25	2024-02-26	2024-02-26	2024-02-26	грузоперевозчиком	2024-02-22	Срочная перевозка, температурный режим +5°C
6	2026-04-15	2026-04-15 12:00:00	2026-04-15	2026-04-15	грузоперевозчиком	2026-04-15	2026-04-15	2026-04-15	2026-04-15	грузоотправителем	2026-04-15	аааа
\.


--
-- Name: Адреса_компании_id_адреса_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Адреса_компании_id_адреса_seq"', 1, false);


--
-- Name: Адреса_лиц_id_адреса_лиц_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Адреса_лиц_id_адреса_лиц_seq"', 1, false);


--
-- Name: Адреса_перевозк_id_адреса_перево_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Адреса_перевозк_id_адреса_перево_seq"', 4, true);


--
-- Name: Акт_о_поврежден_id_акт_о_поврежде_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Акт_о_поврежден_id_акт_о_поврежде_seq"', 1, true);


--
-- Name: Акт_об_оказании__id_акт_об_оказани_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Акт_об_оказании__id_акт_об_оказани_seq"', 2, true);


--
-- Name: Груз_id_груз_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Груз_id_груз_seq"', 62, true);


--
-- Name: Доверенность_на_id_доверенность__seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Доверенность_на_id_доверенность__seq"', 1, false);


--
-- Name: Договор_id_договор_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Договор_id_договор_seq"', 24, true);


--
-- Name: Должности_id_должности_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Должности_id_должности_seq"', 1, false);


--
-- Name: Заявка_на_грузо_id_заявка_на_груз_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Заявка_на_грузо_id_заявка_на_груз_seq"', 13, true);


--
-- Name: Заявление_о_сме_id_заявление_о_см_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Заявление_о_сме_id_заявление_о_см_seq"', 2, true);


--
-- Name: Клиенты_id_клиенты_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Клиенты_id_клиенты_seq"', 17, true);


--
-- Name: Компания_id_компания_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Компания_id_компания_seq"', 1, false);


--
-- Name: Лица_id_лица_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Лица_id_лица_seq"', 33, true);


--
-- Name: Материалы_id_материалы_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Материалы_id_материалы_seq"', 4, true);


--
-- Name: Населенный_пунк_id_населенный_пу_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Населенный_пунк_id_населенный_пу_seq"', 14, true);


--
-- Name: Новые_адреса_id_новые_адреса_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Новые_адреса_id_новые_адреса_seq"', 3, true);


--
-- Name: Обращения_id_обращения_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Обращения_id_обращения_seq"', 16, true);


--
-- Name: Отственные_лица_id_отственные_ли_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Отственные_лица_id_отственные_ли_seq"', 7, true);


--
-- Name: Перечень_груза_id_перечень_груза_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Перечень_груза_id_перечень_груза_seq"', 128, true);


--
-- Name: Регион_id_регион_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Регион_id_регион_seq"', 6, true);


--
-- Name: Реквизиты_id_реквизиты_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Реквизиты_id_реквизиты_seq"', 1, false);


--
-- Name: Сотрудники_id_сотрудники_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Сотрудники_id_сотрудники_seq"', 16, true);


--
-- Name: Список_типов_тр_id_список_типов_т_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Список_типов_тр_id_список_типов_т_seq"', 32, true);


--
-- Name: Счет_id_счет_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Счет_id_счет_seq"', 12, true);


--
-- Name: Типы_адреса_id_типы_адреса_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Типы_адреса_id_типы_адреса_seq"', 1, false);


--
-- Name: Типы_материалов_id_типы_материал_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Типы_материалов_id_типы_материал_seq"', 8, true);


--
-- Name: Типы_транспортн_id_типы_транспор_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Типы_транспортн_id_типы_транспор_seq"', 1, false);


--
-- Name: Улица_id_улица_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Улица_id_улица_seq"', 31, true);


--
-- Name: Условия_перевоз_id_условия_перев_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public."Условия_перевоз_id_условия_перев_seq"', 6, true);


--
-- Name: Адреса_компании Адреса_компании_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_компании"
    ADD CONSTRAINT "Адреса_компании_pkey" PRIMARY KEY ("id_адреса");


--
-- Name: Адреса_лиц Адреса_лиц_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_лиц"
    ADD CONSTRAINT "Адреса_лиц_pkey" PRIMARY KEY ("id_адреса_лиц");


--
-- Name: Адреса_перевозки Адреса_перевозки_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_перевозки"
    ADD CONSTRAINT "Адреса_перевозки_pkey" PRIMARY KEY ("id_адреса_перевозки");


--
-- Name: Акт_о_повреждении_груза Акт_о_повреждении_груза_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Акт_о_повреждении_груза"
    ADD CONSTRAINT "Акт_о_повреждении_груза_pkey" PRIMARY KEY ("id_акт_о_повреждении_груза");


--
-- Name: Акт_об_оказании_услуг Акт_об_оказании_услуг_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Акт_об_оказании_услуг"
    ADD CONSTRAINT "Акт_об_оказании_услуг_pkey" PRIMARY KEY ("id_акт_об_оказании_услуг");


--
-- Name: Груз Груз_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Груз"
    ADD CONSTRAINT "Груз_pkey" PRIMARY KEY ("id_груз");


--
-- Name: Доверенность_на_грузоперевозку Доверенность_на_грузоперевозку_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Доверенность_на_грузоперевозку"
    ADD CONSTRAINT "Доверенность_на_грузоперевозку_pkey" PRIMARY KEY ("id_доверенность_на_грузоперевозку");


--
-- Name: Договор Договор_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Договор"
    ADD CONSTRAINT "Договор_pkey" PRIMARY KEY ("id_договор");


--
-- Name: Должности Должности_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Должности"
    ADD CONSTRAINT "Должности_pkey" PRIMARY KEY ("id_должности");


--
-- Name: Заявка_на_грузоперевозку Заявка_на_грузоперевозку_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявка_на_грузоперевозку"
    ADD CONSTRAINT "Заявка_на_грузоперевозку_pkey" PRIMARY KEY ("id_заявка_на_грузоперевозку");


--
-- Name: Заявление_о_смене_транспорта_или_п Заявление_о_смене_транспорта_ил_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявление_о_смене_транспорта_или_п"
    ADD CONSTRAINT "Заявление_о_смене_транспорта_ил_pkey" PRIMARY KEY ("id_заявление_о_смене_транспорта_или");


--
-- Name: Клиенты Клиенты_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Клиенты"
    ADD CONSTRAINT "Клиенты_pkey" PRIMARY KEY ("id_клиенты");


--
-- Name: Компания Компания_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Компания"
    ADD CONSTRAINT "Компания_pkey" PRIMARY KEY ("id_компания");


--
-- Name: Лица Лица_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Лица"
    ADD CONSTRAINT "Лица_pkey" PRIMARY KEY ("id_лица");


--
-- Name: Материалы Материалы_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Материалы"
    ADD CONSTRAINT "Материалы_pkey" PRIMARY KEY ("id_материалы");


--
-- Name: Населенный_пункт Населенный_пункт_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Населенный_пункт"
    ADD CONSTRAINT "Населенный_пункт_pkey" PRIMARY KEY ("id_населенный_пункт");


--
-- Name: Новые_адреса Новые_адреса_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Новые_адреса"
    ADD CONSTRAINT "Новые_адреса_pkey" PRIMARY KEY ("id_новые_адреса");


--
-- Name: Обращения Обращения_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Обращения"
    ADD CONSTRAINT "Обращения_pkey" PRIMARY KEY ("id_обращения");


--
-- Name: Отдел Отдел_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Отдел"
    ADD CONSTRAINT "Отдел_pkey" PRIMARY KEY ("id_отдел");


--
-- Name: Ответственные_лица Отственные_лица_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Ответственные_лица"
    ADD CONSTRAINT "Отственные_лица_pkey" PRIMARY KEY ("id_ответственные_лица");


--
-- Name: Перечень_груза Перечень_груза_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Перечень_груза"
    ADD CONSTRAINT "Перечень_груза_pkey" PRIMARY KEY ("id_перечень_груза");


--
-- Name: Регион Регион_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Регион"
    ADD CONSTRAINT "Регион_pkey" PRIMARY KEY ("id_регион");


--
-- Name: Реквизиты Реквизиты_id_компания_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Реквизиты"
    ADD CONSTRAINT "Реквизиты_id_компания_key" UNIQUE ("id_компания");


--
-- Name: Реквизиты Реквизиты_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Реквизиты"
    ADD CONSTRAINT "Реквизиты_pkey" PRIMARY KEY ("id_реквизиты");


--
-- Name: Сотрудники Сотрудники_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Сотрудники"
    ADD CONSTRAINT "Сотрудники_pkey" PRIMARY KEY ("id_сотрудники");


--
-- Name: Список_типов_транспортных_средств Список_типов_транспортных_сред_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Список_типов_транспортных_средств"
    ADD CONSTRAINT "Список_типов_транспортных_сред_pkey" PRIMARY KEY ("id_список_типов_транспортных_средс");


--
-- Name: Счет Счет_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Счет"
    ADD CONSTRAINT "Счет_pkey" PRIMARY KEY ("id_счет");


--
-- Name: Типы_адреса Типы_адреса_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Типы_адреса"
    ADD CONSTRAINT "Типы_адреса_pkey" PRIMARY KEY ("id_типы_адреса");


--
-- Name: Типы_материалов Типы_материалов_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Типы_материалов"
    ADD CONSTRAINT "Типы_материалов_pkey" PRIMARY KEY ("id_типы_материалов");


--
-- Name: Типы_транспортных_средств Типы_транспортных_средств_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Типы_транспортных_средств"
    ADD CONSTRAINT "Типы_транспортных_средств_pkey" PRIMARY KEY ("id_типы_транспортных_средств");


--
-- Name: Улица Улица_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Улица"
    ADD CONSTRAINT "Улица_pkey" PRIMARY KEY ("id_улица");


--
-- Name: Условия_перевозки Условия_перевозки_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Условия_перевозки"
    ADD CONSTRAINT "Условия_перевозки_pkey" PRIMARY KEY ("id_условия_перевозки");


--
-- Name: Заявление_о_смене_транспорта_или_п fk_zayavlenie_ulica; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявление_о_смене_транспорта_или_п"
    ADD CONSTRAINT fk_zayavlenie_ulica FOREIGN KEY ("id_улица") REFERENCES public."Улица"("id_улица");


--
-- Name: Адреса_компании Адреса_компании_id_компания_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_компании"
    ADD CONSTRAINT "Адреса_компании_id_компания_fkey" FOREIGN KEY ("id_компания") REFERENCES public."Компания"("id_компания");


--
-- Name: Адреса_компании Адреса_компании_id_типы_адреса_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_компании"
    ADD CONSTRAINT "Адреса_компании_id_типы_адреса_fkey" FOREIGN KEY ("id_типы_адреса") REFERENCES public."Типы_адреса"("id_типы_адреса");


--
-- Name: Адреса_компании Адреса_компании_id_улица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_компании"
    ADD CONSTRAINT "Адреса_компании_id_улица_fkey" FOREIGN KEY ("id_улица") REFERENCES public."Улица"("id_улица");


--
-- Name: Адреса_лиц Адреса_лиц_id_лица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_лиц"
    ADD CONSTRAINT "Адреса_лиц_id_лица_fkey" FOREIGN KEY ("id_лица") REFERENCES public."Лица"("id_лица");


--
-- Name: Адреса_лиц Адреса_лиц_id_типы_адреса_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_лиц"
    ADD CONSTRAINT "Адреса_лиц_id_типы_адреса_fkey" FOREIGN KEY ("id_типы_адреса") REFERENCES public."Типы_адреса"("id_типы_адреса");


--
-- Name: Адреса_лиц Адреса_лиц_id_улица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_лиц"
    ADD CONSTRAINT "Адреса_лиц_id_улица_fkey" FOREIGN KEY ("id_улица") REFERENCES public."Улица"("id_улица");


--
-- Name: Адреса_перевозки Адреса_перевозк_id_условия_перев_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_перевозки"
    ADD CONSTRAINT "Адреса_перевозк_id_условия_перев_fkey" FOREIGN KEY ("id_условия_перевозки") REFERENCES public."Условия_перевозки"("id_условия_перевозки");


--
-- Name: Адреса_перевозки Адреса_перевозки_id_улица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Адреса_перевозки"
    ADD CONSTRAINT "Адреса_перевозки_id_улица_fkey" FOREIGN KEY ("id_улица") REFERENCES public."Улица"("id_улица");


--
-- Name: Акт_о_повреждении_груза Акт_о_повреждении_гру_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Акт_о_повреждении_груза"
    ADD CONSTRAINT "Акт_о_повреждении_гру_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Акт_об_оказании_услуг Акт_об_оказании_услуг_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Акт_об_оказании_услуг"
    ADD CONSTRAINT "Акт_об_оказании_услуг_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Доверенность_на_грузоперевозку Доверенность_на_грузо_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Доверенность_на_грузоперевозку"
    ADD CONSTRAINT "Доверенность_на_грузо_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Доверенность_на_грузоперевозку Доверенность_на_грузопе_id_улица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Доверенность_на_грузоперевозку"
    ADD CONSTRAINT "Доверенность_на_грузопе_id_улица_fkey" FOREIGN KEY ("id_улица") REFERENCES public."Улица"("id_улица");


--
-- Name: Договор Договор_id_компания_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Договор"
    ADD CONSTRAINT "Договор_id_компания_fkey" FOREIGN KEY ("id_компания") REFERENCES public."Компания"("id_компания");


--
-- Name: Должности Должности_id_компания_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Должности"
    ADD CONSTRAINT "Должности_id_компания_fkey" FOREIGN KEY ("id_компания") REFERENCES public."Компания"("id_компания");


--
-- Name: Должности Должности_отдел_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Должности"
    ADD CONSTRAINT "Должности_отдел_fkey" FOREIGN KEY ("отдел") REFERENCES public."Отдел"("id_отдел");


--
-- Name: Заявка_на_грузоперевозку Заявка_на_грузо_id_условия_перев_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявка_на_грузоперевозку"
    ADD CONSTRAINT "Заявка_на_грузо_id_условия_перев_fkey" FOREIGN KEY ("id_условия_перевозки") REFERENCES public."Условия_перевозки"("id_условия_перевозки");


--
-- Name: Заявка_на_грузоперевозку Заявка_на_грузоперево_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявка_на_грузоперевозку"
    ADD CONSTRAINT "Заявка_на_грузоперево_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Заявление_о_смене_транспорта_или_п Заявление_о_сме_id_типы_транспор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявление_о_смене_транспорта_или_п"
    ADD CONSTRAINT "Заявление_о_сме_id_типы_транспор_fkey" FOREIGN KEY ("id_типы_транспортных_средств") REFERENCES public."Типы_транспортных_средств"("id_типы_транспортных_средств");


--
-- Name: Заявление_о_смене_транспорта_или_п Заявление_о_смене_тра_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Заявление_о_смене_транспорта_или_п"
    ADD CONSTRAINT "Заявление_о_смене_тра_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Клиенты Клиенты_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Клиенты"
    ADD CONSTRAINT "Клиенты_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Клиенты Клиенты_id_лица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Клиенты"
    ADD CONSTRAINT "Клиенты_id_лица_fkey" FOREIGN KEY ("id_лица") REFERENCES public."Лица"("id_лица");


--
-- Name: Материалы Материалы_id_акт_о_повреждении_г_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Материалы"
    ADD CONSTRAINT "Материалы_id_акт_о_повреждении_г_fkey" FOREIGN KEY ("id_акт_о_повреждении_груза") REFERENCES public."Акт_о_повреждении_груза"("id_акт_о_повреждении_груза");


--
-- Name: Материалы Материалы_id_типы_материалов_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Материалы"
    ADD CONSTRAINT "Материалы_id_типы_материалов_fkey" FOREIGN KEY ("id_типы_материалов") REFERENCES public."Типы_материалов"("id_типы_материалов");


--
-- Name: Населенный_пункт Населенный_пункт_id_регион_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Населенный_пункт"
    ADD CONSTRAINT "Населенный_пункт_id_регион_fkey" FOREIGN KEY ("id_регион") REFERENCES public."Регион"("id_регион");


--
-- Name: Новые_адреса Новые_адреса_id_заявление_о_смен_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Новые_адреса"
    ADD CONSTRAINT "Новые_адреса_id_заявление_о_смен_fkey" FOREIGN KEY ("id_заявление_о_смене_транспорта_или") REFERENCES public."Заявление_о_смене_транспорта_или_п"("id_заявление_о_смене_транспорта_или");


--
-- Name: Новые_адреса Новые_адреса_id_улица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Новые_адреса"
    ADD CONSTRAINT "Новые_адреса_id_улица_fkey" FOREIGN KEY ("id_улица") REFERENCES public."Улица"("id_улица");


--
-- Name: Обращения Обращения_id_лица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Обращения"
    ADD CONSTRAINT "Обращения_id_лица_fkey" FOREIGN KEY ("id_лица") REFERENCES public."Лица"("id_лица");


--
-- Name: Обращения Обращения_id_менеджера_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Обращения"
    ADD CONSTRAINT "Обращения_id_менеджера_fkey" FOREIGN KEY ("id_менеджера") REFERENCES public."Сотрудники"("id_сотрудники");


--
-- Name: Отдел Отдел_компания_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Отдел"
    ADD CONSTRAINT "Отдел_компания_fkey" FOREIGN KEY ("компания") REFERENCES public."Компания"("id_компания");


--
-- Name: Ответственные_лица Отственные_лица_id_акт_о_поврежд_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Ответственные_лица"
    ADD CONSTRAINT "Отственные_лица_id_акт_о_поврежд_fkey" FOREIGN KEY ("id_акт_о_повреждении_груза") REFERENCES public."Акт_о_повреждении_груза"("id_акт_о_повреждении_груза");


--
-- Name: Ответственные_лица Отственные_лица_id_доверенность__fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Ответственные_лица"
    ADD CONSTRAINT "Отственные_лица_id_доверенность__fkey" FOREIGN KEY ("id_доверенность_на_грузоперевозку") REFERENCES public."Доверенность_на_грузоперевозку"("id_доверенность_на_грузоперевозку");


--
-- Name: Ответственные_лица Отственные_лица_id_сотрудники_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Ответственные_лица"
    ADD CONSTRAINT "Отственные_лица_id_сотрудники_fkey" FOREIGN KEY ("id_сотрудники") REFERENCES public."Сотрудники"("id_сотрудники");


--
-- Name: Ответственные_лица Отственные_лица_id_счет_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Ответственные_лица"
    ADD CONSTRAINT "Отственные_лица_id_счет_fkey" FOREIGN KEY ("id_счет") REFERENCES public."Счет"("id_счет");


--
-- Name: Перечень_груза Перечень_груза_id_груз_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Перечень_груза"
    ADD CONSTRAINT "Перечень_груза_id_груз_fkey" FOREIGN KEY ("id_груз") REFERENCES public."Груз"("id_груз");


--
-- Name: Перечень_груза Перечень_груза_id_заявка_на_груз_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Перечень_груза"
    ADD CONSTRAINT "Перечень_груза_id_заявка_на_груз_fkey" FOREIGN KEY ("id_заявка_на_грузоперевозку") REFERENCES public."Заявка_на_грузоперевозку"("id_заявка_на_грузоперевозку");


--
-- Name: Реквизиты Реквизиты_id_компания_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Реквизиты"
    ADD CONSTRAINT "Реквизиты_id_компания_fkey" FOREIGN KEY ("id_компания") REFERENCES public."Компания"("id_компания");


--
-- Name: Реквизиты Реквизиты_id_лица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Реквизиты"
    ADD CONSTRAINT "Реквизиты_id_лица_fkey" FOREIGN KEY ("id_лица") REFERENCES public."Лица"("id_лица");


--
-- Name: Сотрудники Сотрудники_id_должности_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Сотрудники"
    ADD CONSTRAINT "Сотрудники_id_должности_fkey" FOREIGN KEY ("id_должности") REFERENCES public."Должности"("id_должности");


--
-- Name: Сотрудники Сотрудники_id_лица_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Сотрудники"
    ADD CONSTRAINT "Сотрудники_id_лица_fkey" FOREIGN KEY ("id_лица") REFERENCES public."Лица"("id_лица");


--
-- Name: Список_типов_транспортных_средств Список_типов_тр_id_типы_транспор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Список_типов_транспортных_средств"
    ADD CONSTRAINT "Список_типов_тр_id_типы_транспор_fkey" FOREIGN KEY ("id_типы_транспортных_средств") REFERENCES public."Типы_транспортных_средств"("id_типы_транспортных_средств");


--
-- Name: Список_типов_транспортных_средств Список_типов_тр_id_условия_перев_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Список_типов_транспортных_средств"
    ADD CONSTRAINT "Список_типов_тр_id_условия_перев_fkey" FOREIGN KEY ("id_условия_перевозки") REFERENCES public."Условия_перевозки"("id_условия_перевозки");


--
-- Name: Счет Счет_id_договор_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Счет"
    ADD CONSTRAINT "Счет_id_договор_fkey" FOREIGN KEY ("id_договор") REFERENCES public."Договор"("id_договор");


--
-- Name: Улица Улица_id_населенный_пункт_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Улица"
    ADD CONSTRAINT "Улица_id_населенный_пункт_fkey" FOREIGN KEY ("id_населенный_пункт") REFERENCES public."Населенный_пункт"("id_населенный_пункт");


--
-- PostgreSQL database dump complete
--

