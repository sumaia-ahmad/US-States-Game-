import pandas
import turtle 
screen = turtle.Screen()
screen.title("U.S. States Game")
image = "blank_states_img.gif"
turtle.addshape (image)
turtle.shape(image)

data= pandas.read_csv("50_states.csv")

all_states = data.state.to_list()
guessed_states = []

while len(guessed_states)< 50 :
      answer_state = screen.textinput(title=f"{len(guessed_states)}/50 states correct" , 
                                      prompt= "what's another state's name?").title()
      if answer_state == "Exit" :
           missing_ststes = [states for states in all_states if states not in guessed_states ]
           new_data= pandas.DataFrame(missing_ststes)
           new_data.to_csv("states_to_learn.csv")
           break
        #  missing_states =[]
        #  for states in all_states :
        #      if states not in guessed_states :
        #          missing_states.append(states)
        #  new_data= pandas.DataFrame(missing_states)
        #  new_data.to_csv("states_to_learn.csv")
        #  break
    #if answer_state is one of the states in all the states of the 50 states.csv
      if answer_state in all_states :
          guessed_states.append(answer_state)
          t= turtle.Turtle()
          t.hideturtle()
          t.penup()
          # if they got it right :
          state_data= data[data.state== answer_state]
          # create a turtle to write the name of the state at the state's x and y coordate 
          t.goto(state_data.x.item() , state_data.y.item())
          t.write(answer_state)
#states to learn csv:





screen.exitonclick()




