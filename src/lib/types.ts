export interface CocktailIngredient {
  name: string;
  amountMl: number | null;
  note: string | null;
  raw: string;
}

export interface Cocktail {
  id: string;
  name: string;
  category: string;
  type: string;
  served: string | null;
  glass: string | null;
  method: string;
  notes: string | null;
  image: {
    src: string | null;
    alt: string;
  };
  ingredients: CocktailIngredient[];
}
